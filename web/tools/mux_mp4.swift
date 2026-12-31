import AVFoundation
import CoreGraphics
import CoreImage
import Foundation
import ImageIO
import UniformTypeIdentifiers

// Usage: swift mux_mp4.swift <frames.rgb> <audio.wav> <out16x9.mp4> <out9x16.mp4> <keyframes_dir>
let args = CommandLine.arguments
guard args.count >= 6 else {
    fputs("Usage: mux_mp4.swift frames.rgb audio.wav out16x9.mp4 out9x16.mp4 keyframes_dir\n", stderr)
    exit(2)
}

let framesPath = args[1]
let audioPath = args[2]
let out16x9 = args[3]
let out9x16 = args[4]
let kfDir = args[5]

let srcW = 320
let srcH = 200
let frameBytes = srcW * srcH * 3
let fps: Int32 = 60
let totalFrames = 1800

try? FileManager.default.createDirectory(atPath: kfDir, withIntermediateDirectories: true)

func savePNG(_ pixels: UnsafePointer<UInt8>, width: Int, height: Int, path: String) {
    let cs = CGColorSpaceCreateDeviceRGB()
    let data = CFDataCreate(nil, pixels, width * height * 4)!
    let provider = CGDataProvider(data: data)!
    let cgImg = CGImage(
        width: width,
        height: height,
        bitsPerComponent: 8,
        bitsPerPixel: 32,
        bytesPerRow: width * 4,
        space: cs,
        bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.noneSkipFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue),
        provider: provider,
        decode: nil,
        shouldInterpolate: false,
        intent: .defaultIntent
    )!
    let url = URL(fileURLWithPath: path) as CFURL
    let dest = CGImageDestinationCreateWithURL(url, UTType.png.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(dest, cgImg, nil)
    CGImageDestinationFinalize(dest)
}

// Fast lookup table to upscale 320x200 RGB24 -> BGRA32 with crisp CRT scanlines & subtle crimson bloom
func upscaleFrame(
    src: UnsafePointer<UInt8>,
    dst: UnsafeMutablePointer<UInt8>,
    dstW: Int,
    dstH: Int,
    xMap: [Int],
    yMap: [Int],
    scanWeight: [Int],
    vigLUT: [Int],
    padX: Int,
    padY: Int,
    fitW: Int,
    fitH: Int
) {
    // Background fill (deep C64 obsidian crimson #0a0003)
    let totalPx = dstW * dstH
    if padX > 0 || padY > 0 {
        for i in 0..<totalPx {
            let o = i * 4
            dst[o] = 6
            dst[o + 1] = 0
            dst[o + 2] = 16
            dst[o + 3] = 255
        }
    }
    for dy in 0..<fitH {
        let sy = yMap[dy]
        let sw = scanWeight[dy]
        let rowOff = (dy + padY) * dstW * 4
        let srcRow = sy * srcW * 3
        for dx in 0..<fitW {
            let sx = xMap[dx]
            let sOff = srcRow + sx * 3
            let dOff = rowOff + (dx + padX) * 4
            let vig = vigLUT[dy * fitW + dx]
            let factor = (sw * vig) >> 8 // 0..256
            let r = (Int(src[sOff]) * factor) >> 8
            let g = (Int(src[sOff + 1]) * factor) >> 8
            let b = (Int(src[sOff + 2]) * factor) >> 8
            dst[dOff] = UInt8(min(255, b))
            dst[dOff + 1] = UInt8(min(255, g))
            dst[dOff + 2] = UInt8(min(255, r))
            dst[dOff + 3] = 255
        }
    }
}

func makeLUTs(dstW: Int, dstH: Int, fitW: Int, fitH: Int) -> ([Int], [Int], [Int], [Int]) {
    var xMap = [Int](repeating: 0, count: fitW)
    for dx in 0..<fitW { xMap[dx] = min(srcW - 1, (dx * srcW) / fitW) }
    var yMap = [Int](repeating: 0, count: fitH)
    var scanWeight = [Int](repeating: 256, count: fitH)
    let scaleY = max(1, fitH / srcH)
    for dy in 0..<fitH {
        yMap[dy] = min(srcH - 1, (dy * srcH) / fitH)
        let sub = dy % scaleY
        // Crisp C64 CRT scanline darkening on the bottom line of each pixel row
        scanWeight[dy] = (sub == scaleY - 1 && scaleY >= 3) ? 178 : 256
    }
    var vigLUT = [Int](repeating: 256, count: fitW * fitH)
    let cx = Double(fitW) * 0.5
    let cy = Double(fitH) * 0.5
    for dy in 0..<fitH {
        let ny = (Double(dy) - cy) / cy
        for dx in 0..<fitW {
            let nx = (Double(dx) - cx) / cx
            let d2 = nx * nx + ny * ny
            let v = max(0.76, 1.0 - 0.14 * d2)
            vigLUT[dy * fitW + dx] = Int(v * 256.0)
        }
    }
    return (xMap, yMap, scanWeight, vigLUT)
}

func encodeVideo(outPath: String, dstW: Int, dstH: Int, saveKeyframes: Bool, bitrate: Int) throws {
    try? FileManager.default.removeItem(atPath: outPath)
    let outURL = URL(fileURLWithPath: outPath)
    let writer = try AVAssetWriter(outputURL: outURL, fileType: .mp4)

    let videoSettings: [String: Any] = [
        AVVideoCodecKey: AVVideoCodecType.h264,
        AVVideoWidthKey: dstW,
        AVVideoHeightKey: dstH,
        AVVideoCompressionPropertiesKey: [
            AVVideoAverageBitRateKey: bitrate,
            AVVideoMaxKeyFrameIntervalKey: 60,
            AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
        ],
    ]
    let videoInput = AVAssetWriterInput(mediaType: .video, outputSettings: videoSettings)
    videoInput.expectsMediaDataInRealTime = false

    let attrs: [String: Any] = [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
        kCVPixelBufferWidthKey as String: dstW,
        kCVPixelBufferHeightKey as String: dstH,
    ]
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: videoInput, sourcePixelBufferAttributes: attrs)
    writer.add(videoInput)

    // Audio reader (Blood-generated 48kHz stereo WAV)
    let audioAsset = AVURLAsset(url: URL(fileURLWithPath: audioPath))
    let audioSem = DispatchSemaphore(value: 0)
    var audioTrack: AVAssetTrack?
    Task {
        audioTrack = try? await audioAsset.loadTracks(withMediaType: .audio).first
        audioSem.signal()
    }
    audioSem.wait()

    let reader = try AVAssetReader(asset: audioAsset)
    let audioReadSettings: [String: Any] = [
        AVFormatIDKey: kAudioFormatLinearPCM,
        AVLinearPCMBitDepthKey: 16,
        AVLinearPCMIsFloatKey: false,
        AVLinearPCMIsBigEndianKey: false,
        AVLinearPCMIsNonInterleaved: false,
    ]
    let audioReaderOut = AVAssetReaderTrackOutput(track: audioTrack!, outputSettings: audioReadSettings)
    reader.add(audioReaderOut)

    let audioWriteSettings: [String: Any] = [
        AVFormatIDKey: kAudioFormatMPEG4AAC,
        AVNumberOfChannelsKey: 2,
        AVSampleRateKey: 48000,
        AVEncoderBitRateKey: 192000,
    ]
    let audioInput = AVAssetWriterInput(mediaType: .audio, outputSettings: audioWriteSettings)
    audioInput.expectsMediaDataInRealTime = false
    writer.add(audioInput)

    // Compute centered integer-friendly fit box preserving 16:10 C64 aspect ratio
    let scale = min(dstW / srcW, dstH / srcH)
    let fitW = srcW * max(1, scale)
    let fitH = srcH * max(1, scale)
    let padX = (dstW - fitW) / 2
    let padY = (dstH - fitH) / 2
    let (xMap, yMap, scanWeight, vigLUT) = makeLUTs(dstW: dstW, dstH: dstH, fitW: fitW, fitH: fitH)

    print("Encoding \(outPath) (\(dstW)x\(dstH), C64 canvas \(fitW)x\(fitH) at (\(padX),\(padY)))...")
    writer.startWriting()
    writer.startSession(atSourceTime: .zero)
    reader.startReading()

    let fh = try FileHandle(forReadingFrom: URL(fileURLWithPath: framesPath))
    defer { try? fh.close() }

    let keySet: [Int: String] = [
        155: "01-boot.png",
        360: "02-drip-ring.png",
        780: "03-avalanche-cpu.png",
        1020: "04-meltdown-awsnap.png",
        1220: "05-sha256-drop.png",
        1620: "06-happy-new-year.png",
    ]

    let vGroup = DispatchGroup()
    vGroup.enter()
    let vQueue = DispatchQueue(label: "video.encode")
    var fIdx = 0
    videoInput.requestMediaDataWhenReady(on: vQueue) {
        while videoInput.isReadyForMoreMediaData {
            if fIdx >= totalFrames {
                videoInput.markAsFinished()
                vGroup.leave()
                return
            }
            guard let chunk = try? fh.read(upToCount: frameBytes), chunk.count == frameBytes else {
                videoInput.markAsFinished()
                vGroup.leave()
                return
            }
            var pbOpt: CVPixelBuffer?
            CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &pbOpt)
            guard let pb = pbOpt else {
                fputs("Failed to allocate pixel buffer\n", stderr)
                exit(1)
            }
            CVPixelBufferLockBaseAddress(pb, [])
            let dstPtr = CVPixelBufferGetBaseAddress(pb)!.assumingMemoryBound(to: UInt8.self)
            chunk.withUnsafeBytes { rawBuf in
                let srcPtr = rawBuf.bindMemory(to: UInt8.self).baseAddress!
                upscaleFrame(
                    src: srcPtr, dst: dstPtr,
                    dstW: dstW, dstH: dstH,
                    xMap: xMap, yMap: yMap,
                    scanWeight: scanWeight, vigLUT: vigLUT,
                    padX: padX, padY: padY, fitW: fitW, fitH: fitH
                )
                if saveKeyframes, let name = keySet[fIdx] {
                    savePNG(dstPtr, width: dstW, height: dstH, path: "\(kfDir)/\(name)")
                }
            }
            CVPixelBufferUnlockBaseAddress(pb, [])
            let pts = CMTime(value: CMTimeValue(fIdx), timescale: fps)
            adaptor.append(pb, withPresentationTime: pts)
            fIdx += 1
        }
    }

    let aGroup = DispatchGroup()
    aGroup.enter()
    let aQueue = DispatchQueue(label: "audio.encode")
    audioInput.requestMediaDataWhenReady(on: aQueue) {
        while audioInput.isReadyForMoreMediaData {
            if let sample = audioReaderOut.copyNextSampleBuffer() {
                audioInput.append(sample)
            } else {
                audioInput.markAsFinished()
                aGroup.leave()
                return
            }
        }
    }

    vGroup.wait()
    aGroup.wait()

    let finSem = DispatchSemaphore(value: 0)
    writer.finishWriting { finSem.signal() }
    finSem.wait()
    if writer.status != .completed {
        fputs("AVAssetWriter failed: \(writer.error?.localizedDescription ?? "unknown")\n", stderr)
        exit(1)
    }
    let sz = (try? FileManager.default.attributesOfItem(atPath: outPath)[.size] as? Int) ?? 0
    print("  DONE \(outPath) (\(sz) bytes)")
}

try encodeVideo(outPath: out16x9, dstW: 1280, dstH: 800, saveKeyframes: true, bitrate: 10_000_000)
try encodeVideo(outPath: out9x16, dstW: 1080, dstH: 1920, saveKeyframes: false, bitrate: 10_000_000)
print("ALL TRAILERS MUXED SUCCESSFULLY")
