#!/bin/sh
# Generated from the checked source manifest. Every program runs afresh.
set -eu
cd "$(dirname "$0")"
root=$PWD
laps=${1:-2}
case "$laps" in forever) ;; ''|0*|*[!0-9]*) exit 2;; esac
export WASMER_TELEMETRY_ENABLED=false
command -v wasmer >/dev/null || { echo "Need Wasmer 7.6.0" >&2; exit 1; }
if command -v sha256sum >/dev/null;then
    hash(){ sha256sum "$@"; }
else
    hash(){ shasum -a 256 "$@"; }
fi
hash -c assets.sha256 >/dev/null
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
trap 'exit 130' INT TERM HUP
cp core.blood "$tmp/current"
cd "$tmp"
check(){
    got=$(hash "$1")
    if [ "${got%% *}" != "$2" ]; then
        echo "Mismatch after $3. Expected $2, got $got" >&2
        exit 1
    fi
}
blood(){
    wasmer run --offline "$root/guests/bloodc.wasm" >blood.wasm &&
    wasmer run --offline ./blood.wasm </dev/null
}
wat(){
    wasmer run --offline "$root/guests/wat.wasm" >out.wasm &&
    wasmer run --offline ./out.wasm </dev/null
}
compiled(){
    mkdir cc
    cat >cc/input
    sh "$root/drivers/cc.sh" "$1" "$root" "$tmp/cc" || return 1
    rm -rf cc
}
stage(){
    label=$1;expected=$2;shift 2
    (ulimit -f 2097152; ulimit -t 90; "$@") <current >next || { echo "Failed $label" >&2;exit 1; }
    check next "$expected" "$label"
    printf '%s  %s\n' "$label" "$expected"
    mv next current
}
lap=0
while :;do
    lap=$((lap+1))
    cp current start
    check current c1ab71548ccbbc60911fa670906fea265c1b147de55dea62c50ad2b41b74cf99 start
    stage 001-blood 05222df7eda3cdfb3378c5651a401a2165d3bb2d0bda9cac6b652d04bdcd925d blood
    stage 002-doma f5e193a82e9a1eeacaf9e4d6ef036fcb509113ea59568f460f3bf87eed46e248 wasmer run --offline "$root/guests/goteamagdoma.wasm"
    stage 003-gismo ee29ac002bcee8df90b6dc554edc0a4e7b69a28c6e7cb8d100311d1663a0b86b wasmer run --offline "$root/guests/goteamaggismo.wasm"
    stage 004-buresu 19fa15e81a0b45c70fa38e49eabbc5e6d0e439cc343ae1f0bc101c5cc2973e6f wasmer run --offline "$root/guests/goteamagburesu.wasm"
    stage 005-keai f25d5e7862e42fc079fa4a86a05ae379d95b834014736ce14bee50a2a497c368 wasmer run --offline "$root/guests/goteamagkeai.wasm"
    stage 006-vanta 65fbd117b0b464e8463470419ddfd03c2ed0a7e14ee564e8a6a6d0db88870f61 wasmer run --offline "$root/guests/goteamafvanta.wasm"
    stage 007-ymir b8da5bbef4f844f39b85a2a5a04cfab7070443522c51f065fb649973e6dd6ce9 wasmer run --offline "$root/guests/goteamacymir.wasm"
    stage 008-mica_auzzy 32e2593746e44a98d3e0001609b1b43e7e84f9694afc9cbc444dac96e9c10f0f wasmer run --offline "$root/guests/goteamabmica_auzzy.wasm"
    stage 009-ual 59135d9ff5a9428e1a3b0dc03287f13af3c87ee2062a77dab530a8e916c41249 wasmer run --offline "$root/guests/goteamabual.wasm"
    stage 010-gomad 7b53a6c5964d78d92e26a4714d6c4d97c53dbe53b6ce29e4f3376461f314929d wasmer run --offline "$root/guests/goteamafgomad.wasm"
    stage 011-islisp cfed55d1693f691f5f8946d15cb90d940b2e39ef151c00118602dfe93885f8e3 wasmer run --offline "$root/guests/goteamafislisp.wasm"
    stage 012-hummus 2a5c402669a5d4536b736bd493c66a8eadc21261638cfd90ec0e2db6349e22cf wasmer run --offline "$root/guests/goteamafhummus.wasm"
    stage 013-algebrite f3989e71f740213e4bdda593fd5ecfe29ce9faa7fddef12d3fd73af4cdbd26d0 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/algebrite.js
    stage 014-qgo 01f1b74c420d92e1e1ab9d6f45361e5274c8274564201ec4d45723401ccd4d40 wasmer run --offline "$root/guests/goteamtqlang.wasm"
    stage 015-mareal 6e821166187eef7236c79f548df6a5aaa02da50c086fd98dca1a2103c0cae409 wasmer run --offline "$root/guests/goteamtmareal.wasm"
    stage 016-lua 0651652c144e578073cb7ca8233827b71d234892263d3ec673e8688939eaa415 wasmer run --offline "$root/guests/lua.wasm" -- -
    stage 017-blc 4ed97fbcf9295a5893faec4a83edc45e8edd5f1cdce9dc9affd57d3f7ed68d17 wasmer run --offline "$root/guests/blc8.wasm"
    stage 018-checkmate 4fc0bb44f438868293589ba69e8ebd7b1b95ec8811500e89c95719163feda6a9 wasmer run --offline "$root/guests/teamrustf.wasm" -- checkmate
    stage 019-tcl 439089832e0bebc13900f3441debbaabb8134c65ef1275d6b959dcb66576fa90 wasmer run --offline "$root/guests/tcl.wasm"
    stage 020-apl e47c999bea1382e31189b7368e0809a273f24d55dd968a6793b06f08e2de0c97 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/apl.js
    stage 021-mars 867d6fd7bfd49b466f4a9bfcfa7a71e1298504bbea52d474a400d34496f07e67 wasmer run --offline "$root/guests/goteamwmars.wasm"
    stage 022-sh 598508a029d84fb2de4b65bf2c43c486528270b3f55feec79646ca8c3341145c wasmer run --offline "$root/guests/govm.wasm" -- sh
    stage 023-ilang 85341f231b9ac8d8ba44d5ab5848a83b324e2ab6cac216570013fce95a5008a2 wasmer run --offline "$root/guests/goteamyilang.wasm"
    stage 024-bpp 0d4d9f934e16b77c18c0d57662367afd679aaf05a002efeb493201109c41b46a wasmer run --offline "$root/guests/goteamwbpp.wasm"
    stage 025-gravity 23305e31d907ca3e8dd601aab5c83aea95fe5cfc5fc2d2c9dbbc4f81bf50930b wasmer run --offline "$root/guests/gravity.wasm"
    stage 026-sunda d440ea8e56b5d9d4ba8716ebd0f402a32c8f4c86dc9f06e7f9154774ec828287 wasmer run --offline "$root/guests/goteamwsunda.wasm"
    stage 027-berry 8fc44f75b889c4cc341e63506980d6b218f0f9129f11b6d93350e8888ba4abc0 wasmer run --offline "$root/guests/berry.wasm"
    stage 028-pocket 4a4f7cd54e23e51bc20c621bf2b2839ee803e5ea11ab04daadde6cfd8caefc2b wasmer run --offline "$root/guests/pocket.wasm"
    stage 029-jexl bd5f14650bb6427bf3e0f14529d8b89b5cbeae369386ecd597131302f174d24e wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/jexl.js
    stage 030-nyx bdaab06671b3c1b3d17fbf9b4317a4b68255a55a03329bb35a6996c3cc8c14a1 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsd-nyx.js
    stage 031-rockstar d72081f9db2fee2d2347840ef413f2d6ad1c286eef03621ae36f10b618107bd2 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyhost/main.py rockstar
    stage 032-java 240ebf6573cf62c0012a13dc67d7a4ebbeb82ded019287a712992293bb1541c1 wasmer run --offline "$root/guests/teamrustc.wasm" -- java
    stage 033-rexx b63f88123eda194014cd4eebb3405e80bdbb1b2c0d51a72a5a7985cf5d8fed73 wasmer run --offline "$root/guests/teamrustc.wasm" -- rexx
    stage 034-chip 04190e335f01de1583e8d3ea5a3177058f36bbb8dedbe6b00b23dd3a212bfb22 wasmer run --offline "$root/guests/goteamuchip.wasm"
    stage 035-sed 1b8e4144ad24d78c69a1b6c56d62695fcff6bc3424822902525f056083f24bed wasmer run --offline "$root/guests/sed.wasm"
    stage 036-ruby b2cb6a158280b0244c214c671af2d8f09bc6d3471fcb46f35300a779220eff32 wasmer run --offline "$root/guests/ruby.wasm" -- --disable-gems -
    stage 037-whitespace 6afab3c809cdbc65152cede477493a830e6df454eaefea37222026bfbd9ab497 wasmer run --offline "$root/guests/wsfast.wasm"
    stage 038-unlambda 4b97758a6437e776216c80391bf5de4ca57ffdfdfcee2cfe0bab9f4d5397d067 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/ruby.wasm" -- --disable-gems /tools/unlambda.rb
    stage 039-sams 8862474a1e238f640b1fbfa95af4704cda120bf556915c175cffe1115f5bda51 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbe-sams.js
    stage 040-mawa fc6929d09d6985c9e7fc285915145343273acd466b895ca57b723010acacab14 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbc-mawa.js
    stage 041-dart 158a17d5ccf69f08ceeb1f21f7ebeccdf13887db537c1d47912e168ce0c9c2a7 wasmer run --offline "$root/guests/teamrustcs.wasm"
    stage 042-jambo 08a07e8bf0dec076530abafcec250c12e970701bc8aff6a6bf8ca7f51e1b91ef wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsba-jambo.js
    stage 043-rustleaf ee946031d01902f735e2451c9ace6daf3c7e27b0a6b0bf180087d85ec5834ff1 wasmer run --offline "$root/guests/teamrustcb.wasm"
    stage 044-uni 078f7a98df7fcee78866f2882d63f7857c18e0cbc0ec9c4e5e41178f8629cbbd wasmer run --offline "$root/guests/teamrustcm.wasm"
    stage 045-somni 798e54bc72412997b5f64fd430dc58cebdb0aaec137386c9bf4164dbf8c70331 wasmer run --offline "$root/guests/teamrustcp.wasm"
    stage 046-taurine ec3b24c7d454e45637266ee5fb49688ab09d204ccfc210e467401b06640c3ab0 wasmer run --offline "$root/guests/teamrustci.wasm"
    stage 047-whisper 596421361bd4331bfed64e0d41c27917a9ccbff737cbe4948384cdd434d38315 wasmer run --offline "$root/guests/teamrustcf.wasm"
    stage 048-velo aefa0606093725f0c993c91303b8c5bf0ae3efbc10db3c74fce7e906f47dd4ff wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsq-velo.js
    stage 049-ez 54125d57d2b13446bf188e333188ba62c5a09f7ac68b4409eb1a85d316ac2a21 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsh-ez.js
    stage 050-snobol4 a1653619fa0a7ed35b3f566c50a148ff90c71b2047906fa0739a26413868f33e wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsg-snobol4.js
    stage 051-quassaunt 6e20737100613b57d50a86cc510f366affd8e94a117ec4a54f77736d15cae39e wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py quassaunt
    stage 052-eval 3186434f523336a6d310ca6c8eb4aea447a7575f884f821bb256ba45dadaad01 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py eval
    stage 053-morrow 3f758c4c9ae20ec5c429c3c683589d479bf4c6e1ff41c651c2f9314c0e06e3b6 wasmer run --offline "$root/guests/teamrustf.wasm" -- morrow
    stage 054-miller 0f0ffb873409070df00630fba9105da6aa1d86ea97284e883e92a969245a0446 wasmer run --offline "$root/guests/goteamcmiller.wasm"
    stage 055-bloblang d912a00f8e5f8c1d0a9ac0e8c0876f25bfab59ed18830b0bad89b09c969c048d wasmer run --offline "$root/guests/goteamcbloblang.wasm"
    stage 056-soft bfe5924a943b88db857005062675c4824e6d25f7a724f94b507b2ed6b66ceb48 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsc-soft.js
    stage 057-mimo af4784bf25f30a9922ff3d47be5e84f5f823e3aafe0c17930aa0a8872163d25e wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsc-mimo.js
    stage 058-calcium 82f052ee47c4aa2f3590038e773d628707e2dfd0c20493e257b178d36bcfd705 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsc-calcium.js
    stage 059-jin 5faa4bb8246ef3cd50de0d46cad976189d0c5c24e63145f95b56af8cfa2db726 wasmer run --offline "$root/guests/goteamgjin.wasm"
    stage 060-rust d50973fd0896cc6a28e06f5a068acff93e33a09677ca718d3e7c3c40b522c751 wasmer run --offline "$root/guests/teamruste.wasm"
    stage 061-rils f97dec4f334c6bc12d955d402b76e5a60cc231da4850719bcdec3f99e6c33c70 wasmer run --offline "$root/guests/teamrustd.wasm" -- rils
    stage 062-neu df7e6a125aa1c903e1d7172ca520b297b4da29f6b807a316b0c0f12a014c183b wasmer run --offline "$root/guests/goteamacneu.wasm"
    stage 063-rhue 77658cd3b6b082198a31faf3ee69eb57048b01d394c18b62d6ad07f02aa58426 wasmer run --offline "$root/guests/teamrustd.wasm" -- rhue
    stage 064-thue 2c31b7b79215563a5604a6898896766e0e839249cfd4b8ef7692c8beedf91ce0 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/ruby.wasm" -- --disable-gems /tools/thue.rb
    stage 065-zenlang d27087d25a63c8f70e43d5d686fd231c3338453776f39fd60bde58c0ea5be5f4 wasmer run --offline "$root/guests/teamrustk.wasm" -- zenlang
    stage 066-slashes 6713610f65634221bc3b6e06468b9c745870044ddb34b7e73b7a4c408077d03c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- /tools/slashes.py
    stage 067-basic 733edfd6bdce071bca6b4c4290315b76e8401c5b1255a0294b69e4350d124c5e wasmer run --offline "$root/guests/basic.wasm"
    stage 068-underload c12a0f8ae3e01638837691899a8ba3b93e4ff1f0d785d5d9cfc340e73b48a6c4 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- /tools/underload.py
    stage 069-0587 ef73d9d7ec7979e6520409c888dd7e3ca9c51dfbeb6feaca105945651958f928 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/0587.js
    stage 070-harmony ee5f4cc154064b926d5cb44a0875e13636b6b88709ca9846a399f40b21f7caaa wasmer run --offline "$root/guests/goteamaeharmony.wasm"
    stage 071-php 2fbfa1e7319ffe4b0987fd0c0c189bfebb748fa1f56e54df52eea5bcb073b0d4 wasmer run --offline "$root/guests/php.wasm" -- -q
    stage 072-subleq d16f4367118e89c902e6cc886fc6bcccaa628d52228586102c62c467a996b199 wasmer run --offline "$root/guests/subleq.wasm"
    stage 073-formcalc 96f6f14ae48310787c281eda6ec87069434f787f53c7846b9cc5b5e1c3423c0d wasmer run --offline "$root/guests/teamrustcq.wasm"
    stage 074-simpleline 09ff3f0c22aac330c3e370b36d88899c1402976ea50edbe5844fe48f2d14a856 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbe-simpleline.js
    stage 075-rio 492bdbe584ec9d8b41db99bfe5a751da160b776f43643ac5cca9fde4ccb77f64 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsba-rio.js
    stage 076-loreline 8512c7fbb846db3ec2ca3ace9c4c2fc39cb8aec3da41b56ecc5eb47074d43b88 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsj-loreline.js
    stage 077-stringlang 8d43650d222463c9ad1949dc143926b9693dd1b0f0eda53a3da6b77eca62e0ea wasmer run --offline "$root/guests/goteamfstringlang.wasm"
    stage 078-ecla 1b76e222b0ca500b9ed3d6267d0737144a954631569b7f9dc5e8396ab5109e90 wasmer run --offline "$root/guests/goteameecla.wasm"
    stage 079-dyon 2613956dacfe22f0dc719e60aecb6d107403c18ac8327984f52f13a881020dc5 wasmer run --offline "$root/guests/rustvm.wasm" -- dyon
    stage 080-cheeseburger 5bf66cf99e401d1962d8ce4dbde436b07b6807bb5943eda838c0d3662abf2a6a wasmer run --offline "$root/guests/teamrustaq.wasm" -- cheeseburger
    stage 081-false 72f3e6f07c2f94eb49c447bda5c61ad6b88d605436cdcd5d656b6bcb6c818a2c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/ruby.wasm" -- --disable-gems /tools/false.rb
    stage 082-wren 05da1bcd31a267856f7e569dcc68d33cd91a7f8ac9c5c885241ba90b99d9686a wasmer run --offline "$root/guests/wren.wasm"
    stage 083-stackr 1b440a04e6b6de16e43286cf5a2cd485fcccdc91db80a2813f5a3befa3ae2f52 wasmer run --offline "$root/guests/teamrustad.wasm"
    stage 084-iebel 368ac9685b710b9a9529fad36e727a682a213b4ca6fea6ebc6c4bff414887c7d wasmer run --offline "$root/guests/teamrusto.wasm" -- iebel
    stage 085-squirrel 460d2136dca4ce578665fe6aa436ee6f2e57dd68da627fbef873e0e99df42271 wasmer run --offline "$root/guests/squirrel.wasm"
    stage 086-flipscript 9d832682988ce79f2feb7ad741c5baaffc015c98809192d6dbb5a1b432f87b07 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py flipscript
    stage 087-b_tapemark 5d77e2cf17a559365c9c26ba5d226f320a5505194cff163b7d2fc2376b1b7a4a wasmer run --offline "$root/guests/teamrustap.wasm" -- b_tapemark
    stage 088-nybbleist c9826dc33af6f90e7708565dbf2c59481cea816180ca236621e209f8fd1cc714 wasmer run --offline "$root/guests/teamrustp.wasm" -- nybbleist
    stage 089-awk 09e8c7a6f4f6bf8e3e4c8ba5d61afef2ea1cbbb4132c9ec6a1bac61d79dd119c wasmer run --offline "$root/guests/govm.wasm" -- awk
    stage 090-petal 539e2b9ff9ce58ac7014b49773785ca806f2212f9705aeebff8b732929c26095 wasmer run --offline "$root/guests/teamrustaj.wasm"
    stage 091-suffolk 233682f35d489013b4c4df9e09e35bbb204b5a8c0ec318f9b5fc4f5767f2051c wasmer run --offline "$root/guests/teamrustp.wasm" -- suffolk
    stage 092-jist 766b731c70326a859d672fe46863074852cd06b51fe9e728be2a0a7c624dc24e wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjse-jist.js
    stage 093-colon 6b354c26885238037f7c1d1dd6dc26578cfe55e1be983c1f5b7afacbf522c189 wasmer run --offline "$root/guests/goteamycolon.wasm"
    stage 094-chevron fa8a8ee4785bf8710e8f38d05c0b8dd28fc6d0c27f8a2c62d82392ee6520e9d3 wasmer run --offline "$root/guests/goteamzchevron.wasm"
    stage 095-tel da9950af7c50b812cf4407627a6fdbf53184956aa9c3f409f672ee092d79d4a8 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsd-tel.js
    stage 096-yap 180602b88f95d7720e157a25e7227b46810e6fc230dc6a99e0fae8720dd9401f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsd-yap.js
    stage 097-gicel fc7a4d050d3778f99a5fdc3bfce9a73af6e6265348d98c2c45a0220dc289a0b1 wasmer run --offline "$root/guests/goteamjgicel.wasm"
    stage 098-locrian 0487222e92170b77fe82dc34d2f07dc73e7ee07df838b8b71a269bb8af6af778 wasmer run --offline "$root/guests/teamrustf.wasm" -- locrian
    stage 099-charon 88f8d2c604e9927382a2f0246e5ed53241ade315a2501f3ec39f8dffd4407384 wasmer run --offline "$root/guests/teamrustj.wasm" -- charon
    stage 100-air 76e75d3ed3821f5b6d2ab84cf646ea19abe19a0c55bceabc7044b5015016094e wasmer run --offline "$root/guests/teamrustj.wasm" -- air
    stage 101-kinetik 4f5407426a63609193f13289d24a4e25cc5341dee24009c82bb966149c71a37b wasmer run --offline "$root/guests/teamrusth.wasm" -- kinetik
    stage 102-bc 0eb24917999265e45ff2a7b4dddee460f3e717612072e9e84fba6522ca8aac4b wasmer run --offline "$root/guests/bc.wasm" -- -qP
    stage 103-dash 950a97c8054174fc17156d21d4902b081893575f0605d01436b5e19fc88ec39a wasmer run --offline "$root/guests/teamrustd.wasm" -- dash
    stage 104-openjd c64d0c21eff2e2126909b3f36f705813a027526a5064f11cf1ad77150a350449 wasmer run --offline "$root/guests/teamrustcn.wasm"
    stage 105-simplescript 1026c5fcea19d3dd340dcc404dc1158be8429398fec89087d94db9c02a4382f2 wasmer run --offline "$root/guests/teamrustck.wasm"
    stage 106-python cc7a1c30750a42f5dfa826d5fed7678fabe99a0c046bfd5da4f6b6724569a03d wasmer run --offline "$root/guests/python.wasm" -- -c 'import sys;exec(sys.stdin.buffer.read())'
    stage 107-piet 0395dc8454bb38acaceed458d11898e03a875d723c079eb4acec0bad7eb68c2c wasmer run --offline "$root/guests/piet.wasm" -- -cs 1 -
    stage 108-cloe 858d0c379ba240ada9879cd58dd5d10cc88647fd8c8123953a6e9adc93e27577 wasmer run --offline "$root/guests/goteamarcloe.wasm"
    stage 109-tlang 798e22a7f2af7dabdf878a99411c9936c58c1d796613a0ced5141e977c4bd0d0 wasmer run --offline "$root/guests/goteamaqtlang.wasm"
    stage 110-moonshot bf004527fdba2bc0827fe684376ea359a4056c74466e22454294f15565da8855 wasmer run --offline "$root/guests/goteambamoonshot.wasm"
    stage 111-lito bd8f51505c8e923f6fe61e0ade9adf105fb9ca9671522c98074af0e48c832038 wasmer run --offline "$root/guests/goteamaplito.wasm"
    stage 112-fixmarge 207127f34bcfb7315178b6e0338ef686be4acb957c7d45924c580440a745c726 wasmer run --offline "$root/guests/goteamapfixmarge.wasm"
    stage 113-smalltalk 34e163cd1d904601e739d9edf49675616f1aff959c068e5c2cce915239f265f0 wasmer run --offline "$root/guests/goteamansmalltalk.wasm"
    stage 114-plan a2432dc86bc4b5a7fcd1640aec25279ee296a0c7b01f5cee1181d8c529ee6f5b wasmer run --offline "$root/guests/goteamahplan.wasm"
    stage 115-autoit e399c84580f56573799e9c8def9aac7e684b8b0db470fb8424156d9f9f1e9b96 wasmer run --offline "$root/guests/goteamalautoit.wasm"
    stage 116-octave e3848d61cf3f0b827c7f5f08cdcfb635b8e9957540b00a69ce3f936a455c04b0 wasmer run --offline "$root/guests/goteamamoctave.wasm"
    stage 117-molt 912f7e3b0ef967c27f965a3b861294fb3fcc038fc591e94429948c8e92266261 wasmer run --offline "$root/guests/goteamahmolt.wasm"
    stage 118-survey 72d9d378786da321bc8b499310462a41bc2ee996014d3094fc194ff8c6fefdec wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsw-survey.js
    stage 119-safeexpr ee9371ade087ced8cd54b315bae95aa3aa65f5de7e9d57fe41adde159a95ecf6 wasmer run --offline "$root/guests/teamrustcc.wasm"
    stage 120-vega 129fba062e7a29f89172ae2150da88510a702a493ec94d60eb9ec2967236184e wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsw-vega.js
    stage 121-bbounce dd68fe23efcd8f48869fcaa7f1431348df00b6f36443f27c8eb71912776f2814 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsay-bbounce.js
    stage 122-delang 892c567b0c9bde2b0a2a0a92b23e76c7c478c941c04b783dfcca06ab991e0c0b wasmer run --offline "$root/guests/goteamxdelang.wasm"
    stage 123-shasta a2135640e79839f84213f40b207f084573903a6796039146d3801cc9aa8077e8 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsq-shasta.js
    stage 124-reqproc d01e6f3ce2875a24282b91f82d3281eeeb6c6e48209f67ab1ffce6995ca90fdf wasmer run --offline "$root/guests/goteamfreqproc.wasm"
    stage 125-wdte 369c6faeca4edc3a2a7f92d7d4ed4edc8dc27fccc8ea1fc408a96c06ac40b1fc wasmer run --offline "$root/guests/goteamewdte.wasm"
    stage 126-mica 3839645799063f5b1bfe491f6a4f92d7a2fd8d7aaf7288d7a40d079600ac1212 wasmer run --offline "$root/guests/teamrustg.wasm" -- mica
    stage 127-thingscript a104cffeadc360bcb6037a1267807c21eee3a9cd0a25b05cc63d3d94abdc12a1 wasmer run --offline "$root/guests/goteamjthingscript.wasm"
    stage 128-cortex f5b3816ea27ec6cf0622a88748633bf30f393271a63b256e467759a02f3ef331 wasmer run --offline "$root/guests/teamrustbj.wasm" -- cortex
    stage 129-xslt 42e50926dddba926344e8d4b74def8787c13ca970aaeedc60d61c60d2855a9a7 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/xslt.js
    stage 130-trml 4f71864763546864492efa2014eafd2ebe2b41882baa5177d39b42ef984c8eb8 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py trml
    stage 131-jsonlogic ae3871145a0b5b455957049daa831f2d387f1f2b71bca64bad57597e4e812a94 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/jsonlogic.js
    stage 132-yaazhi 584cb940d817f58ba711f3d0da90ded167d2407345812ed0d8225ad2154b5314 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjse-yaazhi.js
    stage 133-wang 614c6b0f1a00db369b2ed55fbfc5106ff33df32ce247a474cea85efdbe8f437e wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjse-wang.js
    stage 134-cao 61807498126a5515f254d25c2c730a525a8b038bca6af3b58462a0c94fd3fd0d wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsd-cao.js
    stage 135-jmespath 890d30cc27fe36e01dee0ac1b011234a0fb295fdb677f259f2c77362736e0602 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/jmespath.js
    stage 136-combientiem edb7982334c0621dbd657ddbec8fde85fdb39f8beacf766d8a6409305e28a90d wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py combientiem
    stage 137-blisp 01ec7f72c94be5281ec54187924243974b41748a844d7d4600132f69e638a2e1 wasmer run --offline "$root/guests/teamrusth.wasm" -- blisp
    stage 138-c e03e4142e74d0477c2926fe6ef9d2dbb5a44d1e86eefb9a77da300c95e36805c compiled c
    stage 139-boolfuck 480ae4fea53a07e5a4506be81f26f1e2663c06fb34b8ebf62d7f4bc570141cc2 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- /tools/boolfuck.py
    stage 140-binate d182c0359d7694624cc8dd2af348f163a933c54ba8f893d5100e1f4cccf0583c wasmer run --offline "$root/guests/goteambhbinate.wasm"
    stage 141-rez 1165b91db7995eeb92f8ee98d608da9cf121b8801b928928bccbeed8bbf893e6 wasmer run --offline "$root/guests/goteamberez.wasm"
    stage 142-gonu 35893fed8818b543f4b7e0e6fac8f0feaf92998d65eafa55c7e956f95de3e6eb wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbb-gonu.js
    stage 143-tarn f79eeaa2194f54739535e96d8f0594e43b1d9659510184262d49b827e023edf9 wasmer run --offline "$root/guests/goteamaztarn.wasm"
    stage 144-xbasic f50ce75b4a540c40ce09a796d2f20c973dd763a3fe5760c126311d71a67808b8 wasmer run --offline "$root/guests/teamrustca.wasm"
    stage 145-tetherscript 8a4c2fcc823516a8fbd4d008f4f9a30e8a546c454cc79ca52b05e0a75ebc0e47 wasmer run --offline "$root/guests/teamrustch.wasm"
    stage 146-hispano dc28b1fdc72003d3b1770c131432ece3ad5f61e304b02d652f8f74adf322e320 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsj-hispano.js
    stage 147-trac f641bd8effd3c5da896c38ab5d021d87bf3fe9ba07eb76bd2f34c8b4b5588043 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsg-trac.js
    stage 148-taglate 9e0c9786fdc3811e123bde5dde15bab7c5821c6735c81d4494cc2f76c9e2117e wasmer run --offline "$root/guests/teamrusts.wasm" -- taglate
    stage 149-ion 96418edf4863faa74a2648e9ea07862c78d9e24eb5283eb4beecf62ec0ba7c1d wasmer run --offline "$root/guests/teamrustg.wasm" -- ion
    stage 150-kodi beea8e3d6509fbc6a9289ae78e9f495e106dc45e831bdb0d167675173acd52fe wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsf-kodi.js
    stage 151-funct 8f7c5f6e2acd3a830fa4cda8db1a2cb80f043be8708c47d9b016f6e98bed746d wasmer run --offline "$root/guests/teamrustf.wasm" -- funct
    stage 152-aiscript 2936ea57f4f22082a1d0207c53a69cd16085089fee978fd12b398659c63e5681 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/aiscript.js
    stage 153-denver b105e6f4a633dc7cbe2578f46b6b9b2f8f6d7a22b76eb3d0baf77e3b83088bd9 wasmer run --offline "$root/guests/teamrustbd.wasm" -- denver
    stage 154-rego 65b5c6f5b877d921f96d56e2dfe86ed15082dcd57f9fe6231dd6f29d0af5ac0f wasmer run --offline "$root/guests/extra.wasm" -- rego
    stage 155-spyglys c75da7a6b0162f93a3abf65ac0f6a02485c360bb2bc31acc86b2495514cd36e5 wasmer run --offline "$root/guests/teamrustbp.wasm"
    stage 156-blo 1bd9317d634232634856995653ff3bf6644174aa4eea233dc7268393790fbbe4 wasmer run --offline "$root/guests/teamrustbb.wasm" -- blo
    stage 157-koto b024ff3c34fc4dc6211a359d751c44f37e8c70f68d2924ce24d13bb921093b6c wasmer run --offline "$root/guests/rustvm.wasm" -- koto
    stage 158-rockscript 17ade11121864ac1046a339d55df17e7249f1fb3a4b7427c3e792223ba9ec426 wasmer run --offline "$root/guests/teamrustm.wasm" -- rockscript
    stage 159-guryvsr 639a41e9bc3aa1ff6805a9b6aa013d016a822ae705969930447580785e668b6b wasmer run --offline "$root/guests/teamrustm.wasm" -- guryvsr
    stage 160-wisp 282b80d59fbb8b78c049c427c22a5dc26ae6f69a79d611997f2c7c15c6c3a644 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/wisp.js
    stage 161-bullean 438eb9b7a5530b9cbe83c9b199ef42702d316583b7c4a8dd0191a94ac08ab5b2 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsav-bullean.js
    stage 162-lits 5c5d5ae3d1e1802f57d794c8c1483eb2e05ae97cce18ee7346d3cad9a07428f3 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/lits.js
    stage 163-grid a27170791c046da13dea8178f1a2c73b19fe54d14858c3f45a82cd5e5933ec29 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsaj-grid.js
    stage 164-bell b86608fd656654bfbe39c1c73fa90153ee1b14587a1c36754eb45401d58d179b wasmer run --offline "$root/guests/goteamhbell.wasm"
    stage 165-mathjs 821e6cc50a35876b2a5b2a8c3cc5958b1a6bfcfa6d290f0da14ca296bb8dbf7c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/mathjs.js
    stage 166-obs 4330f3eb74db620a11b38c0f4ccbee1b4814b5f8042223d6474683c7b7f09f32 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsv-obs.js
    stage 167-smtm 2bfc30b45247c96b7b39892e8306effa03cbdb2709035ba5a025cf56ac399c04 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsaw-smtm.js
    stage 168-narfscript 2c3c82f2e51ebc9cbd12cfe5d3ae7b6d7b59d5bf87f24c207fe5d5269ff405eb wasmer run --offline "$root/guests/goteamynarfscript.wasm"
    stage 169-dlite abafaf30178be2f770975898bf2f68bc3906e4028a9ac8c026816258cdf15fca wasmer run --offline "$root/guests/goteamhdlite.wasm"
    stage 170-kiwi e40d5ab5994879d7fea028e4ba0f83c7d1870a4b91cc2d2d60b7f25ce48b49b5 wasmer run --offline "$root/guests/goteamaakiwi.wasm"
    stage 171-gomix 43d1c84328a6b70b3cc02a1377b4e0b00d5367b06781a3e1008eb52a7fe41947 wasmer run --offline "$root/guests/goteamjgomix.wasm"
    stage 172-tatu c81fb94a99851e60694192651fbf8184367d4b4af9304a2206f303b325f9bbee wasmer run --offline "$root/guests/goteamytatu.wasm"
    stage 173-crab 51ebd8397310938751f49ca52bfde84d87b2eddf25f2b4e53f4f417b746bd3b2 wasmer run --offline "$root/guests/goteamycrab.wasm"
    stage 174-trionex ab3d89155b5b080207bdd0b3797a8666a75dd5e669be846b4b94d25e93f99156 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsh-trionex.js
    stage 175-scheme 3c9a7531e2888d8c5c95c116a824495e715b4ffbe3df0ac499e8e63edbf0747f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/scheme.js
    stage 176-bunkbed a6bd662b0f20b09133a37722f9c0abe2497e88d793bcd86ebaf2690aed6eaf65 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsad-bunkbed.js
    stage 177-realm 0762e91f973b298cf12932e8f429deb0c67ae04f2c6d77df6c1300098708d79f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsag-realm.js
    stage 178-cpp e6b45f09d399ced0108d8fe2b270f3ef624bb0e599f39b6cd6d3020fcb08298f compiled cpp
    stage 179-befunge 93feeba2d331dd5a5dc77c2ef152d35d9fde81e9c5a51aa68bc216c8f07f0ecb wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- /tools/funge.py
    stage 180-grol 6a86d8014fb337304c328c7abf16a86b64d4b646641afd02e316c49c4601a4a3 wasmer run --offline "$root/guests/goteamngrol.wasm"
    stage 181-gabelang d854cd4c3015dfad387c24232753e36903d42278a9328580131b91f1956094c3 wasmer run --offline "$root/guests/teamrustbk.wasm" -- gabelang
    stage 182-nandypants 7ec1424f15362a20882e655a0738d1b34234d7631a3d8f0ce0c6b1dc4ff826b0 wasmer run --offline "$root/guests/teamrustx.wasm" -- nandypants
    stage 183-kop 36d24df4b2419f57f4c6219326ab099c3ee443bdcf26fe4f2ee229c425ecd4cc wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsj-kop.js
    stage 184-wtfscript 7c88d2b9ca82f98caf7b14d13c2463435f57f4120187705c92fb8fc6e7eae619 wasmer run --offline "$root/guests/goteamhwtfscript.wasm"
    stage 185-leal 4d6e3b297042bd684af97b8b4c5e965dcbb3e42410cafb2e6edb6688f1c480a9 wasmer run --offline "$root/guests/goteamhleal.wasm"
    stage 186-jennifer f2fdba5e9d01c3a418577ebecb02479a55a55a7671fe776fb252132e1b87ce48 wasmer run --offline "$root/guests/goteamrjennifer.wasm"
    stage 187-q_bal f90dcc0cd4d0e3b0ab9ca3e903155cc6cb37870a45e351535c69a9a55e29cac9 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py q_bal
    stage 188-bauble 06e8c58a37542600fc1656bd7626d84c434e71c56aa59cefac13d9f6af8dcb7c wasmer run --offline "$root/guests/teamrustg.wasm" -- bauble
    stage 189-mirux ca1804c74703f5286b9c61ae2a773586285ce99daad16c02ef135b2f5a468dfc wasmer run --offline "$root/guests/teamrustg.wasm" -- mirux
    stage 190-nybl ee8e4f0f69e19e8e417303d43f70c98bbe9b78ff96a28f4cd7cf210445912358 wasmer run --offline "$root/guests/teamrustf.wasm" -- nybl
    stage 191-velin f39e055dcda26e6ca641b80c2db50ecdef1672af248d29398b9ac05ae7b0578e wasmer run --offline "$root/guests/teamrustf.wasm" -- velin
    stage 192-1-1 dc7638b0e8f09e01554c5d1b367412840d3709f6daad6ac3d4a74d2110e11802 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/1-1.js
    stage 193-sasak c78b8a318e20fdef9a0f3fedddfd170ce31f009cbcd2503d44c1a60a5e3ba93e wasmer run --offline "$root/guests/goteamadsasak.wasm"
    stage 194-prolog eeb6145b6d419680e592ce89e0aec73f8f51d2844d767d61ee0e793b85222137 wasmer run --offline "$root/guests/govm.wasm" -- prolog
    stage 195-sml f80d1ed1b96143a0b08093d233ac1bd9e3d21ef066bdf5e7eac841b3fbcc7fb6 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/sml.js
    stage 196-wlambda d4965315c374af1374ea17b321cbf88435a8a505c4f3df18bb61f1ad47fab333 wasmer run --offline "$root/guests/rustvm.wasm" -- wlambda
    stage 197-qrain fa33780ab5dd190176bd77f80ecef02af8cf08af7b7699744a5d72179ee0c8e0 wasmer run --offline "$root/guests/teamrustx.wasm" -- qrain
    stage 198-kolon 689414e565ad31f936f99b29479f1b9158de5eea81422e440f3071df2c20bb90 wasmer run --offline "$root/guests/goteamekolon.wasm"
    stage 199-xquery 2e82a1e0be514c75543f3814348f014b51610b64807cd2f405f8fc0db5c9e16c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/xquery.js
    stage 200-super_snusp 384ab121e14c696d0019ddb5f39117de9870e60108272de36014784e3accd373 wasmer run --offline "$root/guests/teamrustal.wasm" -- super_snusp
    stage 201-vertex b3baab0cd64ae61969729e4a9ac00e5fb1d457964a22df8d6a1eb86da519aeb5 wasmer run --offline "$root/guests/goteamrvertex.wasm"
    stage 202-undalang b9924de1930d9aa7777ae12d6db906c59afb3915f634e88bfe7f63193610b0cc wasmer run --offline "$root/guests/goteamrundalang.wasm"
    stage 203-129 7e5716314375ddf599593f6fbaa9ca37f5a13251012d9c02ead30998bd4d7167 wasmer run --offline "$root/guests/teamrustas.wasm" -- 129
    stage 204-ezlang b0a4b1408c66b1961e04a64cbecdfdb5d3edfcd15aadc7104653bcbc182b8dc4 wasmer run --offline "$root/guests/goteamsezlang.wasm"
    stage 205-goonlang c80b96d2753a7aba61988317b6ca953c547950f2e737de300cd481630aa41fa9 wasmer run --offline "$root/guests/goteamsgoonlang.wasm"
    stage 206-nusa 695d22ea796da528c5a41940ee928b84308212d4be4466f12f493f8907721ace wasmer run --offline "$root/guests/goteamsnusa.wasm"
    stage 207-sttp a079e810df879624cc600c89f20f255980d49874cf8de96069a12a2943c5f8c6 wasmer run --offline "$root/guests/goteamusttp.wasm"
    stage 208-defunct 380d14e7e17df53da0e6d22bacae127679108f39196c494352e67f980415bdfd wasmer run --offline "$root/guests/goteampdefunct.wasm"
    stage 209-gor 9f8921ea51ea703f9bf5e9877cc85b3beb23e9657fc5ae9f5961ca372e3c6759 wasmer run --offline "$root/guests/goteamngor.wasm"
    stage 210-jsonata 6dba3f29e827e8a9e149e942c693c8be4328d7d04c53098fddbbac7e4e070d8f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/jsonata.js
    stage 211-ph 66055607f32ca4293811c1d56c55dc13c56cc84b86cc7f8223810f1d6ac00974 wasmer run --offline "$root/guests/teamrustbe.wasm" -- ph
    stage 212-cljs d462bd200acc98ae9a636975cd60f65899cd4b85422ca6a5b3404e270d4c1d1a wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/cljs.js
    stage 213-unicorn 127bb1d47006fba1de8db72d00e02240271bfebc29baeffcd960c6bcc5bbcb3f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsae-unicorn.js
    stage 214-ts bcb1abc2bb6ffdf58319912f04a7a987077d9c1d0b2be8997700df7380728721 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/ts.js
    stage 215-fish 31c3293fd1a9665d72eda4c6a2395a859f0afb90123f18da3e52d051561addfa wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- /tools/fish.py
    stage 216-dtl d4647e064e0ba485a7231eb36c3327468c9318bb900a73477423cf98e3f7dfa5 wasmer run --offline "$root/guests/goteamndtl.wasm"
    stage 217-goose 80e0e69695e771d2f715d6db3bc24ac095d8027942ac4185a5e54868c79b84d6 wasmer run --offline "$root/guests/goteamngoose.wasm"
    stage 218-jumpless_language 91ceb2f55fe92178b7659425adefc04fa45af12477665b5558493b846171356c wasmer run --offline "$root/guests/teamrusty.wasm" -- jumpless_language
    stage 219-rive 65b98d7ad12c0d6ae2cd8698a30e705dc1deb5a47d67be61d7efe20f69f1ab11 wasmer run --offline "$root/guests/goteamerive.wasm"
    stage 220-pangaea ad5beaf8a82b91a2413ad9814275a9b226249ca650b8b9e8dd0f5c542f1b5152 wasmer run --offline "$root/guests/goteamepangaea.wasm"
    stage 221-sonata e4585a02b35392a888ce6cc718e1d38dedcb17cf30846b3cb35eee31c7d580e2 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py sonata
    stage 222-arrai d77cf5b774d763076d8ed14505e151a9a93ee6f3e7f2a568c8d60c5cbf1365d5 wasmer run --offline "$root/guests/goteamcarrai.wasm"
    stage 223-spel 671eb4952802ed35dfcfb35d62384be94804e1b7de2eb77671d3b9e0e71238e3 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsw-spel.js
    stage 224-rhai cc20fe6bbe043c41a1f4b474e380dfedf4ffdea456c96f6015357438e39cfb35 wasmer run --offline "$root/guests/rustvm.wasm" -- rhai
    stage 225-eightyone e580f1a4f94fff8fc0f825ed27ddcd7fe72ab0580426ef24944c147824ff23c5 wasmer run --offline "$root/guests/teamrustl.wasm" -- eightyone
    stage 226-yaar cf27287f9ebb2ad6ca0ff9d833bf55a41b7a44d446325b2ffbfb6dd994e464f1 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsh-yaar.js
    stage 227-jsn 863840a26685c8e41f3a308c48d101cf4c4fac8f9318cdd1f2f20f08e94729ba wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsg-jsn.js
    stage 228-cuneicode 17178a8042beadadc0d77328889345da46a5b3090845ba651495eab9f6901ccd wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsf-cuneicode.js
    stage 229-egg 3e905ac760d486e3296257ce97cdfe6b7c2f1c1dbeda8de2d6c0229f2cb68e0b wasmer run --offline "$root/guests/teamrusth.wasm" -- egg
    stage 230-roy 6f28f711805272791399491cd7f575bd333046fa4ef8831240670bc486b30d9f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/roy.js
    stage 231-ketos f123bd272b2b5a4427e5fb4d0399d95687a89fc3186e468f31090af0c4ffd977 wasmer run --offline "$root/guests/rustvm.wasm" -- ketos
    stage 232-lolcode bc6dd7342c987c4456da7ed2c2ccda0c000e9f5d5909aac6295033a465c65a2e wasmer run --offline "$root/guests/lol.wasm"
    stage 233-golfscript 7a53f57f37eda09d83238a7af444f2526e34251b24309cfd2123d5b56912a383 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/ruby.wasm" -- --disable-gems /tools/golfscript.rb
    stage 234-bit_tilde 725be903a9f92b00e7133b9d188edbddcc5ee908a774a0732037a38c7c4a8513 wasmer run --offline "$root/guests/teamrusto.wasm" -- bit_tilde
    stage 235-samarium e57ac993cdcac4d25de356e6be3e0194ecf63edd962ad6884c102f5f691b25d5 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyhost/main.py samarium
    stage 236-haki 74f16d5c1082861803ad58d3c3e57d2be46ca999ffd7154e0e3ff6fa5f2a3e8e wasmer run --offline "$root/guests/goteamaahaki.wasm"
    stage 237-ivy d4214c58260829f84672079f873bb9067b4fb1909571ed9a0ccda2be90d01166 wasmer run --offline "$root/guests/morego.wasm" -- ivy
    stage 238-aslang 0bdf568a7f5a5da3e6016a1617b8ff80b4d0b1afb676c347b0aebe5b161a237a wasmer run --offline "$root/guests/goteampaslang.wasm"
    stage 239-dustlang d27d78eb1be17ff5e5b08ace7b915cd521dac6fb9d424916b101760b24f1c6b7 wasmer run --offline "$root/guests/goteampdustlang.wasm"
    stage 240-xpath 78a662b576c40a9dce9a45bc91740e09c713c258413c73db166d99738627fca0 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsv-xpath.js
    stage 241-liberation f5851e0ccf437996e3bc48f4588bc43bca1961bd16eceb50ff2f28d9354a4b25 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsam-liberation.js
    stage 242-vv e9c1783d87ca081b90b3040715409175b15ec0631e513afed6682b69fa912927 wasmer run --offline "$root/guests/goteamovv.wasm"
    stage 243-uddin 8ca7ceebb804984a566e7a4c393e30939f4d2a54516fe6cb8dc793e34033e8c8 wasmer run --offline "$root/guests/goteamsuddin.wasm"
    stage 244-fluxlang 7ccf903b36156189cc83409aaf03ab56882501a64b15b7d6d0b1a1b2a482aa9c wasmer run --offline "$root/guests/goteamsfluxlang.wasm"
    stage 245-lizard 20b60ddfbaea7eb3bb4705e2c501d1cc101739492d70cb032338fe55a67d188c wasmer run --offline "$root/guests/goteamulizard.wasm"
    stage 246-littlelang 5d46925e451b70ccd084222977c0072eeda224a6af44edb54148341e28332e45 wasmer run --offline "$root/guests/goteamplittlelang.wasm"
    stage 247-y4 db77b7150d237183850f33893198c40d201965e5c7e2b1a68b0a792156b71688 wasmer run --offline "$root/guests/goteamiy4.wasm"
    stage 248-go cc292fa438ec5c3f476750bc930ddd2ac9bdcb7a9a34776b943cbaa65f8ecc46 wasmer run --offline "$root/guests/morego.wasm" -- go
    stage 249-aheui 1ba778ce6baf5970a226a0d7c89be4a32428812f512be3543c93feb8793bc3c3 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/ruby.wasm" -- --disable-gems /tools/aheui.rb
    stage 250-bhai b5fd6b81d98f1978139649e6812861d962767398e41c4d54626027770456dcd6 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbe-bhai.js
    stage 251-wjs 4304de7a822ebcda9a45cb5ee2e4aac31251dcb510ac1d3749bcded552f3e34f wasmer run --offline "$root/guests/goteambhwjs.wasm"
    stage 252-gaddis c952963d553f1edae0a8d8b9e9c5909767236585ead974287caa1a3d043ed71b wasmer run --offline "$root/guests/goteambggaddis.wasm"
    stage 253-mallu 2b826932cd5fb1228b56a53caa7d0aa37768094cfaeaa08075c03b73ccce2dc7 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsba-mallu.js
    stage 254-bhidu 197b00213d5e8c98c422e070a6fca6615887355c85b2ebf1803bd8165dabe391 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbf-bhidu.js
    stage 255-funny 5b958718ff4029a8a6183c9237468ac4b73aa29c0dd85b945b039d70d7fe71f4 wasmer run --offline "$root/guests/goteambdfunny.wasm"
    stage 256-loch 20241db33a211f3e4cfb9a6810c941b9c92444075de798bef80f663e059e0038 wasmer run --offline "$root/guests/goteambbloch.wasm"
    stage 257-idiotic d0a81229f663ca4c5f9d249e6adea165dcc8206962980a4afb9d8768edff5359 wasmer run --offline "$root/guests/goteamazidiotic.wasm"
    stage 258-kairo 34cf8ec6579e716d3ad669755d30c57eb07b23b933d9c08c81757954cd7ab35a wasmer run --offline "$root/guests/goteamawkairo.wasm"
    stage 259-jpl 6cf7b532ea99874a0a3c98f5ed52ed9c314d46b43f635db3422c337487fefe5a wasmer run --offline "$root/guests/goteamasjpl.wasm"
    stage 260-baa 2d36ae583e87734b9ee4255c4baff39fd0480b3fcd6735b2113827bc656c9d4a wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsk-baa.js
    stage 261-asomiya 52e2f26622c045e90fe4d1f500f1ab276714aa0c0af4f461fb36c9060e58cd3e wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsk-asomiya.js
    stage 262-jawa 9c94dd08644b97f842525f97bad1a8857df8f3696a30bf69999fb0e056e54a3f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsk-jawa.js
    stage 263-requestscript c456e3abc00e14c96c59ff7abf6eb3a3278e5909ec1f23d76e95c86c99d11cab wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjso-requestscript.js
    stage 264-lny aab55358dfdc7cdfb9d08addadda9d083f1089d47aede843a0a4b6cc8014c482 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsk-lny.js
    stage 265-fomo 9dca51e3ef84067524902d472849abca81d4e5a63027b34c69afc34be36246f0 wasmer run --offline "$root/guests/teamrusth.wasm" -- fomo
    stage 266-gorilla d713fc994545937c93d4eff1e4dcab231a14acf43a19c4dfba3049d12fcddad2 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/gorilla.js
    stage 267-phd 3736d8ad4059a79f7b26955b6c2f9fe355c71ece27b07f7cb195bb081221839d wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsap-phd.js
    stage 268-evalexpr d33ffa3d96a8296a1ff6867e23f2d8fdbdf35ce33b69bb25507356c56f9f9bc8 wasmer run --offline "$root/guests/extra.wasm" -- evalexpr
    stage 269-pogo 25b1ef759a1cba80583331a4b7b246b062f56215209bed420d97b1755a8686c1 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/pogo.js
    stage 270-semper 7bced21db08f50b25cd671a3ddb41c2a9cd765cfddc79aeddc4227152cf4f299 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsak-semper.js
    stage 271-feel 74b16878fc34fd12efc36ccfc1057d4a1b5a50438757429d4cda65142572de37 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/feel.js
    stage 272-toylang 73dd1bdef07ab3feb3caa621bb2833d2f2ff45bf608f1092ed644edba4097f4c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsh-toylang.js
    stage 273-prism 22a7a9938c44ccf5a6b91601840ace191f6d668194783a1842a4b25cd55b722f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsf-prism.js
    stage 274-gscript 046558c36877217d56c23f54138b9d15635eaaa0a576d17f9dd32f15c0cfefab wasmer run --offline "$root/guests/goteamegscript.wasm"
    stage 275-cel 5843f9710272c6b704c9ddcafcaf44e0c4c88bb57346c795d704eb2e0c3809c0 wasmer run --offline "$root/guests/morego.wasm" -- cel
    stage 276-zaban f93bffe70b1802bd30773b29f0d9d59efd39f0a6203a3a85aa28cb81e5ebbcc7 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsd-zaban.js
    stage 277-jsonnet 88a95cb5e3f6e781f51c0f3a792e73bb8604490ee87bb26ef405819ead97bf43 wasmer run --offline "$root/guests/morego.wasm" -- jsonnet
    stage 278-unleash a0bb872d8d08fd4282e40ff78b566cb151211d245c1528215005ad10888c8574 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsai-unleash.js
    stage 279-anko 4d6a5ad4398d89919daa60aa7469e92ece9abb9e780ff5aa205dee3d48df0604 wasmer run --offline "$root/guests/morego.wasm" -- anko
    stage 280-lyang 3459ac7747170c1b5d4186d1da06ff4747e6db6afd4a1365352979dd2b56900f wasmer run --offline "$root/guests/teamrustag.wasm"
    stage 281-decleq 6b58c10538d40261c20d96490314188863e44b4bd0be3c9a8a6261374413fd92 wasmer run --offline "$root/guests/teamrustt.wasm" -- decleq
    stage 282-pointfree 37fbc6a502fffcd613bd03957377aa5709119e40087b6e0668e0e2599b98ab81 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/pointfree.js
    stage 283-forthic afd2a114d3870c910c038ec7315f2c32ed628e116b2263308595a72584ef8c92 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsc-forthic.js
    stage 284-npp 5db6a1c1fe9a6707e0421ec6714455503817d857a7b673835fd1ee9bc3b51d50 wasmer run --offline "$root/guests/goteamahnpp.wasm"
    stage 285-homescript c2f4fbb0cdef00af8e68714c53b461cfcef0d605a1dff08654cef68f6c7e3c99 wasmer run --offline "$root/guests/goteamqhomescript.wasm"
    stage 286-risor b8fb00fc12a992565e458656bfb6b21dd318e3ea23d1c6f0e06caf0e0dba2ed5 wasmer run --offline "$root/guests/morego.wasm" -- risor
    stage 287-stck 149dd9dc6968222ab682bd0f41d19f01fc9ccf32bd0c47e229a4959a8b98d4ee wasmer run --offline "$root/guests/teamrustai.wasm"
    stage 288-pilas 49d7ddfee265e982f129cdde27f0d312fcb47f91c6d2fbb7d893cf2bee0f274a wasmer run --offline "$root/guests/teamrusto.wasm" -- pilas
    stage 289-lumina 472284ea6864bbbca1ac5177167a78cb54ed4df0010177cd8d8a2cf0bfdd18a2 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsy-lumina.js
    stage 290-serenity 971fbf0f4cb3d53cdc4e7da95075bd4a1361a264f6b55f05f2d83ce93e3f875c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsz-serenity.js
    stage 291-kexra 896cd533d3d546b7be89485f430cbfbf7fee72095d94c5091063d149902bd995 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsi-kexra.js
    stage 292-r2lang 8a2f5e24c565e764bc4277096eeb4372a828bb70ba764c46f1339771eada5eca wasmer run --offline "$root/guests/goteamor2lang.wasm"
    stage 293-setanta ccba3e1c79d0720cd6528c1a6093842e6ae257265666404708fb31872db22e3d wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsaz-setanta.js
    stage 294-sdg 9c4a53c463fd5c3d5ef413561f3815c0447a12f1f108f8e37217fbe15a35793f wasmer run --offline "$root/guests/goteamosdg.wasm"
    stage 295-civet a428fb2ea3beebc1db7a466a4cf52bb9df3ecb40cc946f05b9ed3ca09c730b15 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/civet.js
    stage 296-ante f5b63e91cbd4a00fa5553936f3d15928c114ef9257b9e2361983da8dabe21cc9 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/ruby.wasm" -- --disable-gems /tools/ante.rb
    stage 297-pyth 685dfd4c85e49d69bf9af3b1c293a49c0eb9178e46797f0df19d088282980939 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyth/main.py
    stage 298-virt e06a4a100b7aabb05dc347b9a9522b2c5da9ae3dcfca23285664aee31bebe263 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjss-virt.js
    stage 299-ritam 942556677f2e5938808696eb47ebfb30e37e3cdb149e77dd4d1daed4147593ee wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsr-ritam.js
    stage 300-prexcl 952f9bf55f1e94e6c94aebc4ab48778b5eec0ad7c402b503aa7cc3cf9cdf17b2 wasmer run --offline "$root/guests/teamrustl.wasm" -- prexcl
    stage 301-sapphire b00ce652f978a0cf32a4e32e310aaf1fe14e3382f06f828b729bebff35a68c28 wasmer run --offline "$root/guests/teamrusth.wasm" -- sapphire
    stage 302-pip e5b736168b57d86d4d9d4b9301358273bbaad1b528f38d5f5701695767cfee3b wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pip/main.py
    stage 303-sanskrit 6c458ace7c8bbc15aa135a276236a9f3ec574c0d5ec2124b18b82585f5f25dd0 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsd-sanskrit.js
    stage 304-bqn c7b47a1d4314dbc1553a2e7be69ab031f167c1a215b32841c3bbe4a52ff26948 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/bqn.js
    stage 305-gbagbo 61d89cef77dfd50fc8996bd448a52d52a6e08981bda9481b58f2bdb068b1c087 wasmer run --offline "$root/guests/teamrustax.wasm" -- main
    stage 306-pointless 3cb565ddc93385847faafc39b42a7d5c45e732235c267c4c60084b9da414fe22 wasmer run --offline "$root/guests/teamrustaw.wasm" -- pointless
    stage 307-beets 016de1149eca5bc1aeae3d96d71ab47689bdf7d1ed2074c33235ddca31dbdf36 wasmer run --offline "$root/guests/teamrustav.wasm" -- main
    stage 308-smu bff0b7be38bed5fb9ed672a28a9e183a8653df8e12d01a4e334f5250ff66813e wasmer run --offline "$root/guests/teamrustan.wasm" -- smu
    stage 309-filo 19a36965f52b0454a89e64c7c1a5000508155c9f0214e31cc71094bafad728e3 wasmer run --offline "$root/guests/teamrustau.wasm" -- filo
    stage 310-nrpl ae83839c0bdb518de7aa63c46cee55eba33cc88320670eeee167ea43c631a1a0 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsv-nrpl.js
    stage 311-fhir f54e52287b1896c3f4a5632f1b76be28368ac85b52a5c1753649dfe23f3cbb4c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsv-fhir.js
    stage 312-imtx 98d9a9740eb72a92ae121d2c9b698031a9f13b89947f5afa61adc399d9ae1745 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsan-imtx.js
    stage 313-ecal acf4fb5934f1e8b7e53376a4fa4aa0c8cccf5cbe50bf3f33a9c5b73f2dea96a4 wasmer run --offline "$root/guests/goteameecal.wasm"
    stage 314-tildeplusplus 0475e89d22a0e2dc3cb0dba85515020ab24680a08585ae2cb84acc536536836d wasmer run --offline "$root/guests/goteamadtildeplusplus.wasm"
    stage 315-gates 2b504d17d9d68ff469a3fc01a57e60f7382d834f6424992c8472a5d2d35c11b0 wasmer run --offline "$root/guests/goteamangates.wasm"
    stage 316-evalfilter 6f7513981dcd3ceb10ed9bfeaf701f8cd45ce08bb1233daa71d450e404b42123 wasmer run --offline "$root/guests/goteamanevalfilter.wasm"
    stage 317-avenir 22f9b20836459cf6f2d85cc804253fa74e03ef441e74d959bf4808fcd1571c59 wasmer run --offline "$root/guests/goteamanavenir.wasm"
    stage 318-fluxvm 12ee14fdd4fa17d3de4dd3c01a7ebbe3d4e03a811b3d5c85fa3d04c4c51902b7 wasmer run --offline "$root/guests/goteamajfluxvm.wasm"
    stage 319-fluxone 72f5302143c3fb62ee2cbb0750426b3e280e0849b3ee0a1f5927bd246a08b849 wasmer run --offline "$root/guests/goteamajfluxone.wasm"
    stage 320-drift 45bb575071e116ab23de2eaeeedcd444290fb02d0074fe8f37c651daed926933 wasmer run --offline "$root/guests/goteamahdrift.wasm"
    stage 321-prismlang 6c87c1da64f67fd30161a8f424af2e9ea4ff3371ed1cbe6cb079981e5e88b123 wasmer run --offline "$root/guests/goteamahprismlang.wasm"
    stage 322-yal 2ca78111c77b138949f3b1f9a698a257b00e4fa430fc76848eada9e0781beb91 wasmer run --offline "$root/guests/goteamahyal.wasm"
    stage 323-pipelang 1c798ed5611458e9104cf9f60976515bb83f644cc11043c87b4827e219472525 wasmer run --offline "$root/guests/goteamappipelang.wasm"
    stage 324-friston 57e15e21637c90d3dae22cefda123016a4d14f16474ca57107de1571b92bd8cc wasmer run --offline "$root/guests/goteamadfriston.wasm"
    stage 325-k f7d575415a01c29280fed632740fb0e490b84762b4776ad8f310e61bb1dc54f3 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/k.js
    stage 326-tayexpr c79cc746fff23aa76d8db836a891c96bbd29634b10b2f593d330c8d2f7ad8c11 wasmer run --offline "$root/guests/goteamaetayexpr.wasm"
    stage 327-lil 564a0dbe65b062a436f0839ead2a51a03a5a7b1aed3998ff4777a18781cc776b wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/lil.js
    stage 328-dgol c359cf345b8c871e3a959134563652d3171b2b33234393141db6efdee414f998 wasmer run --offline "$root/guests/teamrustay.wasm" -- dgol
    stage 329-prscnt 73e12e618170b74d96ae4e9098e8ad6de08df792fc25ef4b65317f2e39dbc4b6 wasmer run --offline "$root/guests/teamrustat.wasm" -- prscnt
    stage 330-janet fb3d91efb21f980fcd6f74eb6f9ac7147b13e9261723718c215bef805014b523 wasmer run --offline "$root/guests/janet.wasm"
    stage 331-goto10 e3e8773062a0f605aa806b4b7559d7f8c1b79bb2b016a7dc1b57df3335a34226 wasmer run --offline "$root/guests/teamrustaz.wasm" -- goto10
    stage 332-ternlang cf769fbaa6a121f2f8c589df66a5e27d16a49c72132272da6ce426a83ee1f107 wasmer run --offline "$root/guests/teamrustl.wasm" -- ternlang
    stage 333-wat 6354a9468dd77a1196cb52780fc061d8186142559484cab90cb0da4c21a96fe8 wat
    stage 334-slow_acv_mammalian 7cc46204a7df8d901b8c54e42b94e0d808edba1ece7fbeff84e503b5e1858312 wasmer run --offline "$root/guests/teamrustar.wasm" -- slow_acv_mammalian
    stage 335-psalmic 27336e916ee690bc29abdc03c2cbeddf1fbb51d040b194e1f9acf408d6bb4084 wasmer run --offline "$root/guests/teamrusti.wasm" -- psalmic
    stage 336-vodka f07fe7bd682bfb06c3494ef5c9589807cd3f8d2f43df86f12976cf8c38d9221b wasmer run --offline "$root/guests/goteamaavodka.wasm"
    stage 337-lipi 4e1a5ab756d3cb9f837213950f2cae37b5ccbb4d9816079506ee27218431cff0 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsd-lipi.js
    stage 338-algor 7c654feaeedf7f27d042d7a6acca1f8c0ef579cc5b6200e7f24689a26a2d367a wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsd-algor.js
    stage 339-mimas 1ec5f8b95ccaf51180f39e0719a4c7260ac90478e3d95c181b5766af88ced3ca wasmer run --offline "$root/guests/teamrusth.wasm" -- mimas
    stage 340-indo 8bf415903ee311a4f28a14626bac79e5f3abbd69f665eb1baa0c93eec32cd7b0 wasmer run --offline "$root/guests/goteamiindo.wasm"
    stage 341-letterbox 8944891303f67881ddf0f2a3d1a0de548fdd906ad85aff62f8b67c1eefce25c5 wasmer run --offline "$root/guests/teamrustaf.wasm" -- letterbox
    stage 342-hyprlang a03ea1902a65c7107aaa311ffb98a77f6065d641c67f658200103c3801867b10 wasmer run --offline "$root/guests/teamrustf.wasm" -- hyprlang
    stage 343-hy 457b260e59b935f79300459cd1da101a9743dd1b41283c38ad88f7b89e72c5c3 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/hylang.py
    stage 344-logo 1df9052ae8390eeeb746a2e596457a8b5d00438074cc77f2ac1f7074af018cbe wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/logo.js
    stage 345-forth 22a83b428d16f18e33275109faafeb6c0300279c928f2447ab54481758a41958 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/forth.js
    stage 346-fra 13cd8f2712e765ec1bf4cbccd281afb8c179982d8f9e6ee0288ecfcdce259ac3 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsu-fra.js
    stage 347-compo 6497b74da03cee81b28512a7d44bc56f16f5adad867b2c75155f794f7c87eb01 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsy-compo.js
    stage 348-qlang 71e945069a4294ffa57b31f13e7d62dd580382e1cdd45d5619c9f532ab6c822e wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsp-qlang.js
    stage 349-archscript 066660767305725490e0af3da19724d5e745064c895a5fd210b2fd3a7db33169 wasmer run --offline "$root/guests/teamrustbg.wasm" -- archscript
    stage 350-aura eb34189511440bec937ef5f336a2dfb0fe516eb086c34e84780225fd72307699 wasmer run --offline "$root/guests/teamrustbg.wasm" -- aura
    stage 351-candela 746cc7df6c6f44c3d180b6682ceeeb1432f737a49c158fd7991cd11f02d991bd wasmer run --offline "$root/guests/teamrustbg.wasm" -- candela
    stage 352-mechylang 6c8329aa39c2c19d8c1368ce3995a1b4bc3dd25321e1cb3ea6077158c06e5d45 wasmer run --offline "$root/guests/teamrustbh.wasm" -- mechylang
    stage 353-fift 73a149474ddc8d00b697b29b04167ff7fe4149724c009fca4615f36a2b459b4e wasmer run --offline "$root/guests/teamrustk.wasm" -- fift
    stage 354-odlang de624e682bec3aa3927586d68cb2fbbbadaab2651a3ad0d57d4df50892febaf8 wasmer run --offline "$root/guests/goteamfodlang.wasm"
    stage 355-duso 1959ff992a739f20a2071851337ed69ee9e223969e02f1649335d9587d011ceb wasmer run --offline "$root/guests/goteamfduso.wasm"
    stage 356-symel 06b76cf6d7bea79323321a155a36f7ccd105aec1137447bf4a3813d58fb274ea wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsw-symel.js
    stage 357-kavun bd19ac98790f09efd7ed007a6240ea6296e329cf034b66bf546993dbed72e943 wasmer run --offline "$root/guests/goteamekavun.wasm"
    stage 358-rye 145c3edd41649311ce24758cfb812882d8ac2f49618bb8a35a8eea19830e7b2d wasmer run --offline "$root/guests/goteamb.wasm" -- rye
    stage 359-magpie 4ca8bc0d9e8bc2b7046c89a63460ba463377c2ae805f4eae1dd2edd901da4aee wasmer run --offline "$root/guests/goteamb.wasm" -- magpie
    stage 360-container db8cfe02e20ac9bb8c695f481d3461521068ccebfbeb291c75a95bf44f048b95 wasmer run --offline "$root/guests/teamrustao.wasm" -- container
    stage 361-elvish 684b376d2d4106aed576e042db2b11e8ede333a11cb3df9c2540cc88f5abcfea wasmer run --offline "$root/guests/goteamb.wasm" -- elvish
    stage 362-inkle 24c59828dac1cf54ccb06fca41717ee54e723c2c45c80d9752940f16ee9f320d wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsb-inkle.js
    stage 363-spirit 2caad8421333c1c1da5346e83e8a5dec4af92db00f2ab53aa3bda3101c2910bb wasmer run --offline "$root/guests/goteamzspirit.wasm"
    stage 364-azula e9d63fc0e4ccea7b5d43a4c06cfc5d7650f9138bd3643ecd41760076e7aac357 wasmer run --offline "$root/guests/goteamxazula.wasm"
    stage 365-imba ff0e447bc90b8e733b39b5d0532e8d44336148d94e10338ea4f43a34662b289b wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/imba.js
    stage 366-sunrise 97d4f3b3ce4a250800b5f5626816e409bab574588fc6feb0c3686ed19bbb7167 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsaf-sunrise.js
    stage 367-pascal 2f1d1a5c2f4d9b2ad5b378a4e499ef5706a2dee15185f00b939027761c5526df wasmer run --offline "$root/guests/pascal.wasm"
    stage 368-fucklang c308a30e8e0681c5619d2db64ec24b2a9d2dd1f2ab926b3e8c527b697ce02972 wasmer run --offline "$root/guests/goteamahfucklang.wasm"
    stage 369-yacal 2cbc1273769b887f25418947b6bdbbf3df7707dad30d37a00551520f6c26d266 wasmer run --offline "$root/guests/goteamahyacal.wasm"
    stage 370-dhall c32f3c60b823b5724bab3601cce56075fc465cfec1582e279c57bd38b1569b04 wasmer run --offline "$root/guests/extra.wasm" -- dhall
    stage 371-trlang dd6c27c91ffcbc8b8a32cd7f466596252f45881d5fef2982de4d9924022a9c53 wasmer run --offline "$root/guests/teamrusti.wasm" -- trlang
    stage 372-sprout cdb1b33c7383d9f54f8bf4badb1a8a33581d3363dd774b2ce1417caca1b7a93b wasmer run --offline "$root/guests/goteamgsprout.wasm"
    stage 373-amrit 1a2906035da64edb280d66388fc8d797631486e878a715643689d530e007f8cf wasmer run --offline "$root/guests/goteamaaamrit.wasm"
    stage 374-akari c78b1bd8fff64da0b2c0d2bb2fa7ae8b1ba2e688f5cec51a479b477db477da19 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsg-akari.js
    stage 375-owlet 4f29b20f409997f656556a9cbd40efa9655ab75c810ee648118ee80db45d56ef wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsf-owlet.js
    stage 376-xelf 84705bc03fe8050fa547edf65d19ce6b6dd3bfc54c18e1ea6e634c557ff802c8 wasmer run --offline "$root/guests/goteamaoxelf.wasm"
    stage 377-baby df8673b6e706dadb13363588026e16e298eff2a220a97cec664e88f82cd0143e wasmer run --offline "$root/guests/goteamaobaby.wasm"
    stage 378-teal a5744fdeb721732a7599914f2b7ebbe8b9b510e57879e4fe92b30a56301e216d wasmer run --offline --volume "$root/tools:/tools" "$root/guests/lua.wasm" -- /tools/teal.lua
    stage 379-pancake fbc5e48ff18490270b05a5121db6c1f6890a281bdf86325a17be3699515eab96 wasmer run --offline "$root/guests/extra.wasm" -- pancake
    stage 380-speek e89eab49e2546a4e6b6de453c7dd015563785a465abe1146d7baab88b223d5a0 wasmer run --offline "$root/guests/goteambispeek.wasm"
    stage 381-pidgin 5ae00e9f4c532a1f13d24d99eb79d2e91cb94465291d058645138df73f4961dd wasmer run --offline "$root/guests/goteambhpidgin.wasm"
    stage 382-morklerork 607b812c30761cc6e4c1e5bea65da6d067ddf5ea29508b9e01f73a3380bd935d wasmer run --offline "$root/guests/goteambhmorklerork.wasm"
    stage 383-kimchi f77342bbaeac23ba5b944919f5d454dcc0ce36af13843e309eb6cc70de69ca39 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbc-kimchi.js
    stage 384-hokkien ac51946d111fd9bf5ccefcb7a171bce9b9482294abaa0dcbb8549034d8962bfb wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsba-hokkien.js
    stage 385-eloquence a6affb088c2926ac02834462541d3afb7c57f6367f34817c15a0b7681a3aba9f wasmer run --offline "$root/guests/goteamazeloquence.wasm"
    stage 386-anbl dea0ac90722270653c010eab2194f3a068777a4d963a8c08e6495165ae737871 wasmer run --offline "$root/guests/goteambcanbl.wasm"
    stage 387-zaid dd83ff2d3f7eec972cf6bf71a53a4e17c3bdcd945ac7de72a2a6df1451e9c36a wasmer run --offline "$root/guests/goteamayzaid.wasm"
    stage 388-hyperex 3c0f944456792c468e0ed6ced6f36e3f66d443dd1ecd04778b7b3561d6d032a6 wasmer run --offline "$root/guests/goteamayhyperex.wasm"
    stage 389-kkye 6613e99bf9ed7bdf28bdc5c7808bd42905b9ccb1944784b80b16672ff94ca831 wasmer run --offline "$root/guests/goteamaxkkye.wasm"
    stage 390-nuru 9ccadcddf822ff97734ce5ed1cc8e3ee2853a3ae19b18a25f0848c6588c184ca wasmer run --offline "$root/guests/goteamasnuru.wasm"
    stage 391-fazer b146592bfc42dbbd737c36ae3048dfcfe4c2c9fb2d5aa458fc5bc70129beb099 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsm-fazer.js
    stage 392-amr c95d95abf8317b0bec9b99f00254580dfb948ec4268d438df0a0ffb1354139df wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsm-amr.js
    stage 393-nutria c78bf064bf4a2d9bb40fc844fdd84ce9104f2b414487d8e857d10ad2c655a25d wasmer run --offline "$root/guests/goteamjnutria.wasm"
    stage 394-nitrogen fb08554f3fd5f624d40f9a6d6ed48e524627b5db4c2de51ddd24148fa2da0e8b wasmer run --offline "$root/guests/goteamfnitrogen.wasm"
    stage 395-aria 68836b0767524fe37af27f24f48fd3a78262619e127c3074d0578a601bc7eab2 wasmer run --offline "$root/guests/goteamearia.wasm"
    stage 396-goby 139da93b100c3775a8fc816c70d6ade6be68c7989933bf26d54147a7933fcf3c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/goteamb.wasm" -- goby /tools/goby
    stage 397-collatz_multiverse 6ab7d670c006d82ea827bf6084bb8b818b05ae66277eb4a9e09727600aabc917 wasmer run --offline "$root/guests/teamrustt.wasm" -- collatz_multiverse
    stage 398-elk 878088c6027e65c7732818764dbf80df05185d6371d21f434804e975744191da wasmer run --offline "$root/guests/goteamelk.wasm" -- elk
    stage 399-sibilant 41870cc7ebb7eadba16a363516926441588d30ffd85b990b9fbdeab37ff900e5 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/sibilant.js
    stage 400-pove b012fd0838352dc004b2ed9a63bcf5735517a3c0dbe696309422cce8ede18f70 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsau-pove.js
    stage 401-rune 94ed6a7730d6f82076ec8642b6ddd206d4ae40e76e769c6c9cc5798dd79569b1 wasmer run --offline "$root/guests/extra.wasm" -- rune
    stage 402-uiua d9ed5e19d2cc24d4cc997458cbb94d9658fd40620cc2f955e97e44124a394e52 wasmer run --offline "$root/guests/extra.wasm" -- uiua
    stage 403-tower_annoy 3acbff69a44d90f2ab94189837acbcacfbf4e3f394ff931f91b9634add699d8b wasmer run --offline "$root/guests/teamrustba.wasm" -- annoy
    stage 404-hcl 789925318734d0f7041548447e10b3542696a4fc74f0ff3923d417f472da5292 wasmer run --offline "$root/guests/extra.wasm" -- hcl
    stage 405-urd 0be29ed35851e2b319629383f4e30c12a9498132b02aed57678548b4b48f9cc5 wasmer run --offline "$root/guests/teamrusti.wasm" -- urd
    stage 406-naide d63afc58b363f70be51b704ce6d0f01364fc28c8a0c51c9ade9433fb25c1c6dc wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjse-naide.js
    stage 407-zipzap c3d1e8b27b924f3694cc63aadc9e0949eb039b2030ac8d339e5a28674b969c65 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsl-zipzap.js
    stage 408-adz e5b45d8b409202e788c409614e1c0d6be0d7a58093be55d9b0542abf73c12c24 wasmer run --offline "$root/guests/goteamajadz.wasm"
    stage 409-awsl 61991e9850c53124790c2bea56a0c20a695f19a1b4951b578480df1d4f0e3d15 wasmer run --offline "$root/guests/goteamajawsl.wasm"
    stage 410-moon 4996e210d4baf983009f47d9e644cf62eda16e45c8212c855adbf7fe92786833 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/lua.wasm" -- /tools/moon.lua
    stage 411-windy 9266b1260eb107d60a6cc861bcc5c6569e0eb612b365ef474751b7cd5dde067a wasmer run --offline "$root/guests/extra.wasm" -- windy
    stage 412-ly c17647c156054698ed0642375bf4bc2e92559204b363794594be6724a3b40496 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyfour/main.py ly
    stage 413-flax c3d29ce4f89318fb22d2b31173495acffa101a6687b6770c294292a5c3b7a347 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyfour/main.py flax
    stage 414-pushy 005c19999fd5e60bfe5e3e83e26e5a920e63ea612c4fe039f073ebc5ec4afb60 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyfour/main.py pushy
    stage 415-arcyou fc2440bda458012ee6ba75879d9a212da975f3755bc39db4c314534f94e8bb03 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyfour/main.py arcyou
    stage 416-commata 9e92e6239d7611ec1e8f561077d33f3a839c0dfa57efff36737d622d8e7181a3 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyfour/main.py commata
    stage 417-minko 702d06f73f2f3eb30136e9f8858b83af38680692f5b46ac65ead2fa06162087c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyfour/main.py minko
    stage 418-asciidots 6dd5a98bb4be95b791bf9f1bc11bc25508b9eaf7747d8f67568054002fffc071 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyfour/main.py asciidots
    stage 419-haystack 99de302eb1e81fb6002302deb2ea4ef2890ba982755666f7d38cb5b09f1e26c1 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyfour/main.py haystack
    stage 420-seriously a7884e455df1aa6be8b1612e492e94ba62087e47bae66f4f264a9c6e52c1c786 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pygolf/main.py seriously
    stage 421-addpp 6517c793978221d81d2a04731a06f381b1998ee760415f7d764dbb54a9270f24 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pygolf/main.py addpp
    stage 422-jelly 6b3ff9a5d57ec9f24b0a1e138d071464982834661d6a91815a3a8ede589decd8 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pygolf/main.py jelly
    stage 423-paradoc 076c15d36b0616432d8c7309893dc51834c0620880795e649d016affec6554b2 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pygolf/main.py paradoc
    stage 424-thunno2 a0feeace8409743bb8dc4a0668dbdea27967b774903a194b649964fac5408252 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/thunno/main.py
    stage 425-neko a258bd71748985fd7cc7899ee09db7aad63da0f0ce1b88769da48175e6ab0403 wasmer run --offline "$root/guests/goteamaqneko.wasm"
    stage 426-bhojpuri 962257f76706a475b49db20ea91fea760bd24a31aac9fd8ba63dd6fbd2c6a332 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsj-bhojpuri.js
    stage 427-lumos c3d16ff40f8e51609a148d1ab22757ee7a1aa08b88e633f1c51f32cfb9a4b22e wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsj-lumos.js
    stage 428-noob 180e3fb0e66b1037d38cd12a171e5fc2c4096f7c73409e482897d1687b58ffa3 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsj-noob.js
    stage 429-lazarus a0833c66a1b384e2540967ad128baf15e4b5935061c1465c481d16340b5e37f8 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsj-lazarus.js
    stage 430-liyad a836f6ca7bf0e2e086170c8183863df0d57e1318e0224689df829c3679112dd7 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsj-liyad.js
    stage 431-fiddlerscript 209fbd819394fcd1c5db28c929b250e84689cde51d18db13610c809be607b0ad wasmer run --offline "$root/guests/teamrustbi.wasm" -- fiddlerscript
    stage 432-ocypode 4fba74068c3765cca0c70605e219fa9c6dd2cb1e3cb7d8450ee366ce17d46a0f wasmer run --offline "$root/guests/teamrustbi.wasm" -- ocypode
    stage 433-advent 2b9b3a87f8ec01c2a41616f7f15d4b05b335da2de04347817051821550b31366 wasmer run --offline "$root/guests/goteamdadvent.wasm"
    stage 434-expreval 8e87d9171eccc4ab768be76dbc39d84b71895985c88cbdddc37cbba616500307 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/expreval.js
    stage 435-formula 1e6332e04466ae35bad27b7f58fe438e2a97094caa2359764bc926ec36b59495 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/formula.js
    stage 436-lumen ac7e3613932bc526948dcd5f72ff5e52b2888e6b1c5527a44126f631da18a4e4 wasmer run --offline "$root/guests/teamrustj.wasm" -- lumen
    stage 437-cgam 7aa7ea3c8cfa09a5bb9b913f7465fe53bbd8aecc45270161baf9b9e0e705521d wasmer run --offline "$root/guests/goteamarcgam.wasm"
    stage 438-bolehlang 1214758ef7d8fd1577d6c5d0f0d67b5c4bf4de3a3baa91230bf0ae6df73ba4a8 wasmer run --offline "$root/guests/goteamaobolehlang.wasm"
    stage 439-goscript e94aa2e8790a81327a4d9852f6baf85f6146b9da52b2ea7f30ab7ecddf7f4b9b wasmer run --offline "$root/guests/goteamaogoscript.wasm"
    stage 440-arcaflow 6f0bdf501a40cc61b33dbd610751505aa20083066c5bc52363dc642bf57e5326 wasmer run --offline "$root/guests/goteamaiarcaflow.wasm"
    stage 441-sago bfe08e4b2d627aec82209b2ca3240263b4c79933451c0eb189b3f3c0c0aed983 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsg-sago.js
    stage 442-sharif 42942e7651189279ed5b537d599f92d07f26c7b4354f9b45fea510a58ee33960 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsf-sharif.js
    stage 443-bleh 266482196fab103c592bd27fa8a086a81c243dba5146b2420251cafa4fc047bc wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py bleh
    stage 444-filtrex d55e65ba04ab829a75bce515ea205dd8cb7d061331e431fd89024cf34d2c6695 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/filtrex.js
    stage 445-monkey 683eeb3e3a0d37fda0649ae7ac1d0308e61cc7fe36356ddd465d43d37feb3b40 wasmer run --offline "$root/guests/fastmonkey.wasm" -- monkey
    stage 446-coco bb2503e3a5821c059c254667b5d6364802aec461f8dd1073caf8a59ef26342b2 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/coco.js
    stage 447-sym 18a63c3f204a8aa12c5da1881c8d47c33f561d6bbdccf4c20c11f21264f393d6 wasmer run --offline "$root/guests/teamrustk.wasm" -- sym
    stage 448-commonlisp acbd3255c116ca3c380d345ded81cfa1a20a4995aedcdd43bccc0e6c8a194d4c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/commonlisp.js
    stage 449-tinyscript 4520247d9073e02cd661f231c09037692ac3963eda78ab3b3b73945a9ecde758 wasmer run --offline "$root/guests/teamrustcl.wasm"
    stage 450-fipe 2869d3d3c5c13122de3ef1876a41f67644d8620b4ebbaa9498b145e1f3d98e99 wasmer run --offline "$root/guests/teamrustcj.wasm"
    stage 451-ryu b584138a3f114195130c05cd7bdc1b8d0695a8ad2db756d369bdcd16bc2c719f wasmer run --offline "$root/guests/goteamayryu.wasm"
    stage 452-jholey a7799b2db2b91135e671185541f2de6c88bd09ab9de61bbc87cf571e3ac0a75d wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbe-jholey.js
    stage 453-codescr 655c24a1533ecc55d48e5a45e1ed80f61b4dcc8e16e3224c22c9b83c7e3b3557 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbb-codescr.js
    stage 454-odia ad10d40c33ccf55a372efdee80574501a2c55e2423f240d63de46162dd9a6407 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsaz-odia.js
    stage 455-sphinx ce02749e3041a9b1cb489c88e67b6e3f259a722851c3ee8a40eb252543aff07a wasmer run --offline "$root/guests/teamrustbz.wasm"
    stage 456-pine 5f7bf9690edb0aa760c83c95a8aa5e2e6f8307ba9a7d508ea26d1fba2df580e1 wasmer run --offline "$root/guests/teamrustco.wasm"
    stage 457-buildscript 7fece4a6e1069be70dec9f5459dccfb4ca68a05ea96e4a583c4122ef4923b28f wasmer run --offline "$root/guests/goteamacbuildscript.wasm"
    stage 458-littlewing 101cdaabe02451a9117cd6d41315812ee25ee4f4729c8005c66cc68e7fb0e3c6 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsm-littlewing.js
    stage 459-tinyjs 0d9a8e30eb518c0dbb48b34e76cf453c1c874df6f5e01cbab48defe0d4f0bd8b wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsx-tinyjs.js
    stage 460-creativescript_v2 e4ea31e4b2025920e7d8c496d72946341907caa057b0810caaf6874922eef77e wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py creativescript_v2
    stage 461-shen 216c4d1078ec353c1563534f683652b96c35630343c3bf38bb30752dc9dd1381 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsshen.js
    stage 462-yangho 7d210525d9bf3524ca045d36182cfc046a71df10b1d6ddaa64d0f3d8706b7fe5 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsu-yangho.js
    stage 463-floip 5aa1a358a13ea751f03c5797987b213ceaaca388dd3594b9f98ce1a466c0de42 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsu-floip.js
    stage 464-adder 6cd1d00da9eaec6081ab3053df6916ea2ea60300be6369204b89ad9de61e97a8 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsadder.js
    stage 465-elo 4f2eb3dbd2674ddb183bdd41472e139c90170143a70353ce2a97b14567a2dc72 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsw-elo.js
    stage 466-btrance c69e74d9608cb185938d37d6e2b60a4e174c970073c715ed33d90f28475c7842 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsax-btrance.js
    stage 467-ink 5718e16dc88e0d3a67033a6400dbef407eaa4282472b4ae89c64736f8cc5dac8 wasmer run --offline "$root/guests/goteam.wasm" -- ink
    stage 468-oak 58f2166affe436543dbbdf97ba056818d06a648b98edb966e836ba0302086779 wasmer run --offline "$root/guests/goteam.wasm" -- oak
    stage 469-gentee a172538b31952f33ac6c0f6efd7cdc6e7ce92919160e3447b28c30524dbc4fed wasmer run --offline "$root/guests/goteam.wasm" -- gentee
    stage 470-at_slash_quote ae7306b251895d7153f4081050a3ebc8e6b73a99f00b68afb90a0ff4869c2e0d wasmer run --offline "$root/guests/teamrustq.wasm" -- at_slash_quote
    stage 471-kxgxyo ce7c89a838109c6dbb2471e6f743cadbcb3056889fcb1c03d6a5024dc1e1e168 wasmer run --offline "$root/guests/teamrustq.wasm" -- kxgxyo
    stage 472-xin e6ccdc0f010f62ee37faeaf6cc4f5db7ef2049a1abe226987fa75e421c0c3aad wasmer run --offline "$root/guests/goteamdxin.wasm"
    stage 473-vida 713ff52d91951ec2cf3cb1853bb710f40675753ad00ecf4373cfab6053abf461 wasmer run --offline "$root/guests/goteam.wasm" -- vida
    stage 474-clockwise 3874400d48f556049ee1ae817f6efbf9f23d55f4453a7feb6651534ddb0e2784 wasmer run --offline "$root/guests/teamrusts.wasm" -- clockwise
    stage 475-mellifera b028994f4a152dbb0feb6164c17b25490b273310c3eda0f5bcda7de0b3607aac wasmer run --offline "$root/guests/goteamrmellifera.wasm"
    stage 476-hxs 12a6882e3800d68d8962f1688289d37ad6a2f4509fc4a23ddb748adcc317c804 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsc-hxs.js
    stage 477-arc a036ee671985fb515e26f5ef62fbdc1243f9ea861f15301edf15b80e1d4a4194 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsg-arc.js
    stage 478-kin e58ccc27350a9ddff7c8253f0ed4e1a0e33c67b45e81540be64a299698b520d5 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsf-kin.js
    stage 479-rapyd a24059e9d77ea73fea47ae99616afa5bf92801869fe6bde30965e89871bda3f8 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/rapyd.js
    stage 480-intercal b4dcf7b0c721dda4e41200fcca2d8708895f6ae9737955eb6d97d316cc668644 wasmer run --offline "$root/guests/bits.wasm" -- intercal
    stage 481-goya 686ac97edb514947c827a8798ccdeca2c7c7a07c84808126fa783692101b7ab3 wasmer run --offline "$root/guests/goteambggoya.wasm"
    stage 482-namma 16a0c5513df1a7d681c833379fa125470a3b1f14190893221dbf0b46c6655d18 wasmer run --offline "$root/guests/goteamaynamma.wasm"
    stage 483-ludolf 6be28600ba62e08458eeed682d673b142e13ef2e30b615976ecba8cc847a9441 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsaz-ludolf.js
    stage 484-quo ba6a5ab54e7ec47250995fc0e2f64fb401cfbdb5bbba0a48abbbeb8f04a0d994 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsaz-quo.js
    stage 485-indori bfc76d9bfb9e74a956fb1fdcfc22f1af7d0dd98b750860ed468b1ff2533b4f38 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsaz-indori.js
    stage 486-helixexpr ee5418aa33043e8aaaf91993188f2e6a2935a50341ace991764d97e84eef3f59 wasmer run --offline "$root/guests/teamrustcd.wasm"
    stage 487-skit 1d2699f5fb6baec286afd0bc81e97fbd7da53f9ab1a0dbd87fd5f17b110d8cbb wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsy-skit.js
    stage 488-stult 10cd3e13a75b57953045b0659658d4315853b79bfb3572b61d5046686df92888 wasmer run --offline "$root/guests/goteamfstult.wasm"
    stage 489-niks 3c44cfc412ce5a6b147d30d78ea1cf6a617c4c572b79cb50927f410942164b50 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsr-niks.js
    stage 490-ak 98b4f64709f604236caa1709b9788a9794749f020a36840dde4b8562e5003ffd wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjss-ak.js
    stage 491-cdev 24c2a4fe6aab9ca499a3327acdf69d93896e1e904ef49bc3cfd020a266c29c23 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjss-cdev.js
    stage 492-tokype 08c20ca77017bbc7f3b58d23cba7635f02f59b2b8fa433f394efeab84adf3fd0 wasmer run --offline "$root/guests/goteamitokype.wasm"
    stage 493-groq f5da09b107810b12b1b3d83c2daf8e65c5d86a34066794f4de6d7f3ecfa2f50f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsb-groq.js
    stage 494-artppeice 59c3de11043e8c23e9fa73b21e9929aabb0f46d17c1dcae62f3c080d5a67941b wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py artppeice
    stage 495-finx 959e2bf8edaf4e3d4c1f0507e63ec11d9562a779b628d75407655b78c41490d8 wasmer run --offline "$root/guests/teamrustd.wasm" -- finx
    stage 496-dice 8de1962710a6ba714b0c96919081519515c8694e72789db7dbbf6beccdc62bf1 wasmer run --offline "$root/guests/goteam.wasm" -- dice
    stage 497-cowlang ab2b3d3cd98ad3b082ba77f71d03c334aa78a9aed23cc5445cccf3762bf4d81c wasmer run --offline "$root/guests/teamrustz.wasm" -- cowlang
    stage 498-cue 88377312e1dcb3bfa63b00bb285d87e7386692340366c25b2ead04f644188629 wasmer run --offline "$root/guests/goteam.wasm" -- cue
    stage 499-necksheen b41fab4a9cf4a8b5010e40eae48063a64c8c301a2a782a442fca404dd89776f9 wasmer run --offline "$root/guests/teamrustbc.wasm" -- neck
    stage 500-gluon 22a955eeee8dcebe5606146bf0f202db94c2695b5ae8320fb1ce6f93e43d2102 wasmer run --offline "$root/guests/teamrust.wasm" -- gluon
    stage 501-corn c799cc34fd10a6f9ac4043e120dcf51a51b3d423e0585d6bd911bccf9dff918a wasmer run --offline "$root/guests/teamrust.wasm" -- corn
    stage 502-fend 081f5d456f5eaaba01689e70b0ed0bf9c19f540bd9edda6fa0cc0f82a9c191bf wasmer run --offline "$root/guests/teamrust.wasm" -- fend
    stage 503-passerine 47b8bc27bd9e8dbbb29776d729979600c4b4b9cd56396dce97d6a996dde81dae wasmer run --offline "$root/guests/teamrustc.wasm" -- passerine
    stage 504-duckscript 15a2b5c8de06e0c8b00c70ced527be0f43931fb4cea7f7f6fa0a8489057aaff5 wasmer run --offline "$root/guests/teamrust.wasm" -- duckscript
    stage 505-golsp 2b3cc4f5b49d59b7161293b52de5944622792f2a3003ea7201c26b61ed35d1c3 wasmer run --offline "$root/guests/goteamaogolsp.wasm"
    stage 506-peach 807113881f9737efd8cd64abd10bf98d1d72f2e17430305f90ade9f0a0b0a1c1 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsh-peach.js
    stage 507-artemis eb07bca56d734d22c5258f2b53d9b2d3b2c4532812768781c0a515ac2bc17620 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsf-artemis.js
    stage 508-hindil 461c25ed2899b20c9b17d53af488433be1f655247d46c94f196da22493548305 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbf-hindil.js
    stage 509-coffee ac7b9d39181d1bb33f536aeab01004459acde067306bd917d1cb52a6dce55cd8 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/coffee.js
    stage 510-oolang 9b4110ed382ae6ed019c2cec655c63150170c54cdf7a8ae43d388e2489f8274a wasmer run --offline "$root/guests/teamrustk.wasm" -- oolang
    stage 511-01_ d42f86574d8e58c6026543e983496c7870499476fde6c49f3214c4c485b989e6 wasmer run --offline "$root/guests/bits.wasm" -- 01_
    stage 512-pkl 1c79ef796f184d10614e47cd6857241f744497534deb4cffa45e9022d03cdd31 wasmer run --offline "$root/guests/teamrustc.wasm" -- pkl
    stage 513-gummy 6c82322b1414f522566f2eab97214ad4ef7b2bf78ffbaf49fd67a7df3980ee40 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsao-gummy.js
    stage 514-spola 3099d3531fd9df589b431e8931a60a3c18e5661a30e5452cf44a4920700d299b wasmer run --offline "$root/guests/teamrustc.wasm" -- spola
    stage 515-backtape faaa43b44f8389abc6ed85613163abd9339fb8d3c284e50edd3e839fe9b0abca wasmer run --offline "$root/guests/teamrustm.wasm" -- backtape
    stage 516-ludwig_ldg 4b57fc4d4f85b78129e5ceb9c1975308c4ad729a1f3c6e90d5edc321e1c9ef69 wasmer run --offline "$root/guests/goteamvludwig_ldg.wasm"
    stage 517-hanling 638842fa3519fafef4001f20cc4aeaac3c1fb310281e8ae62a6b3f5edc0300bf wasmer run --offline "$root/guests/goteamvhanling.wasm"
    stage 518-tlps b33f89c3421ec86071cf5fba01b99609558b6ade4557eb00437f665a5e4ee41c wasmer run --offline "$root/guests/goteamxtlps.wasm"
    stage 519-polo 3a060d9ed14073a78128e58c73af48faa9691ed3518838d5c526af35389a8647 wasmer run --offline "$root/guests/goteamwpolo.wasm"
    stage 520-fal 2f7338817604636371c54acc98990699cd189f3793efaea26ffb33ca69983232 wasmer run --offline "$root/guests/goteamgfal.wasm"
    stage 521-doge b8f87e0613a3db834ba661f0d16027605d11c9e4a2f64dc4577d81be2aaa8b35 wasmer run --offline "$root/guests/teamrustj.wasm" -- doge
    stage 522-pikalang 6b4816517c38e848d325ad7ed8c8e9c9b8236828df38caede6fd61f301b8d15b wasmer run --offline "$root/guests/goteamadpikalang.wasm"
    stage 523-jsl 24fce11776657416657171f05e7a0d0d1d2e3a95b1e96aeac5e59725ee3898ef wasmer run --offline "$root/guests/goteamzjsl.wasm"
    stage 524-pounce f2f1f35bcba9c56486868b4f5092d7e4a940358289898a9abb3c7e003516203b wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsf-pounce.js
    stage 525-live 3503b810db29e56a3979baedaeb0a0b98153eedda3d4cb86f6773e0bd20b5755 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/live.js
    stage 526-lazyk de5b82d996d97d2f65218de344a734da3e4f921e48f2eb466faf3694ac563894 wasmer run --offline "$root/guests/lazyk.wasm"
    stage 527-pfcl 021316bbf805dba2918a5b04497e28ac8501a4a87f2e6f709da73822993c5f7d wasmer run --offline "$root/guests/teamrustct.wasm"
    stage 528-myriad 8a76347f1bb3602912b3edb8b851702548037ff9e0d014fc6555d80f7cf3beea wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbf-myriad.js
    stage 529-septima bf1c20a238c273e1793c843607e2f47a9183e2e0826ac09216b84878048a2403 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbe-septima.js
    stage 530-glangg 8da137b4a5a293333eebbd37d41a4dbf204397d3c1d8badcd41de2ce91abbc31 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbb-glangg.js
    stage 531-minang 36f2f73e6df138a8e63826fe61ee569a8ece27fc7b28c315dbe7837f75132517 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsbb-minang.js
    stage 532-aster 6be076d91dd8bc473208f5ebf81e56001c663e87c9a926ebf188569544471ccf wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsx-aster.js
    stage 533-nile 8ce9fc58fa11a9ede9968b0331fbd79cbc72c8b7b8b940ba07914151854104e5 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsq-nile.js
    stage 534-gg fcbcfe363bf14db276d6429423ad1b6291e188858ad4cadb647eff6ffc178c48 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsq-gg.js
    stage 535-noxora f6015b83a1131627502d353fdc9986d3ef7af95063c3a5be36e197f51ce9f7cb wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsq-noxora.js
    stage 536-rip 3e12bcfe5640b1a43622afe82adbb2172431d76868e6ce2985e17210d8c461bd wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsq-rip.js
    stage 537-antilang a456ebc3689b001f3fbf18409fa31efd30ef3dcaa110abde660ea68d98394035 wasmer run --offline "$root/guests/goteamtantilang.wasm"
    stage 538-pankti cd0397686756b35b62f3fdab5503ff16ab123d7bd18f1a0f43f72af1ab7f0ff7 wasmer run --offline "$root/guests/goteamaapankti.wasm"
    stage 539-krasl e978d2a98fa3f9e88f7731f5b01b860959429302ffbd9bdabb3e6c4f49f16d57 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsi-krasl.js
    stage 540-inject d27615b35bc96e0809d9f6912eda49f9eb651c4e2c36f6b2ceb7b06f17285180 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py inject
    stage 541-synax 026dbea4bbd8bf5bf0004ace62b90220d00d5bcd252c6d7623d172a31ce60655 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsi-synax.js
    stage 542-calabash 5979b070404a01493de0de729b3f040d178200131ca3b56aaae6e3b51c7f4025 wasmer run --offline "$root/guests/goteammcalabash.wasm"
    stage 543-flowv f9f3f76598d035181f702748f6173103aad0ee5af9520a7155e17522a88433c4 wasmer run --offline "$root/guests/goteammflowv.wasm"
    stage 544-mzs 3cfac57a3645bec5d01776fbfc428b8dd7cc4da81ecba25bbe7b0d3f3b788ef3 wasmer run --offline "$root/guests/goteammmzs.wasm"
    stage 545-dado b4e1c51b47345c6be4aad68aad921d580690d5c3c3e002e1814b1e64c86f25a6 wasmer run --offline "$root/guests/goteammdado.wasm"
    stage 546-veld efe5c87f534d71ee9cca56d78c26d63e7da3f8828af57ad00fa121ce3d4a03e0 wasmer run --offline "$root/guests/goteammveld.wasm"
    stage 547-sht 37d40b120b0dd813b8a5b1494b5c24349a5bea34b1259f98345edcb012a53d1b wasmer run --offline "$root/guests/goteamlsht.wasm"
    stage 548-goblin 4635d7baa2adb5350523b5f58e8688196aeabb4227374637ef8d264c5c1a6c72 wasmer run --offline "$root/guests/goteamngoblin.wasm"
    stage 549-mihan e0dc3f40051b25f95cc01db1d0ee63d38a934c77eafcbca1230ef73facd5176f wasmer run --offline "$root/guests/goteamlmihan.wasm"
    stage 550-pharos aa6e722ca9078e9b8cec29f3062213058bd10ef9cf1bcb93709057447874fc81 wasmer run --offline "$root/guests/goteamnpharos.wasm"
    stage 551-pyle 89b3b82f21cf5543ecf9d9afdcca3b959cc1ad64fdf703288ec59c50785a46bb wasmer run --offline "$root/guests/goteamnpyle.wasm"
    stage 552-pengu cbffb3dd6bab4bdefff5c8af702fb87fabe28732f471cfb54eb62647f9e7d9d3 wasmer run --offline "$root/guests/goteamlpengu.wasm"
    stage 553-rush 6d62855b8de33be449df309f02f4137e0d3a631df9aff29cb5417f02b762118a wasmer run --offline "$root/guests/goteamlrush.wasm"
    stage 554-clank 7ef6e546e5619f88dffe7388a4771f363775c9ed7a752cb64d5ad283f3ea3eb0 wasmer run --offline "$root/guests/goteamlclank.wasm"
    stage 555-noot 5f42d28d0a38e531b2f98be9bcf084aedb0fd5975bee849426bf191c5dc57f09 wasmer run --offline "$root/guests/goteamlnoot.wasm"
    stage 556-tinvm d21b7f6666dbd64e006dd2df09432307d723bf771c72e3cccf852f1e52b8a5bd wasmer run --offline "$root/guests/goteamltinvm.wasm"
    stage 557-bubble 9b6e90ef134c52a3ef903488cdd6df8389dac2c5fbf0a0bef32080ba89483a02 wasmer run --offline "$root/guests/goteamkbubble.wasm"
    stage 558-mack f6e740081871b82fdcdef872c18724100aae66eccf0470dee6f60d7047e9f54f wasmer run --offline "$root/guests/goteamkmack.wasm"
    stage 559-velari 2bab67e1448695f51ffa91039a20218809c642776a12102784fbabf98fe58cde wasmer run --offline "$root/guests/goteamkvelari.wasm"
    stage 560-pluos 6fe5bad008674ed3ab331f53bb545b3d2f6dac3750cdca67951e1732084b6042 wasmer run --offline "$root/guests/goteamkpluos.wasm"
    stage 561-yomi 2d50ecc34747309064382329bd93439f5afc8cf9f37134c2f53960752f5e3c11 wasmer run --offline "$root/guests/teamrusti.wasm" -- yomi
    stage 562-rual cf5a4a7be9a6caa37bbb0a8b23064b615b8ffdcfc58c428b5bfd83347553994b wasmer run --offline "$root/guests/teamrustg.wasm" -- rual
    stage 563-krab dc83321e1c92e8512113832ff72e361cde2fc8226b3b96f39a630965c0b7376f wasmer run --offline "$root/guests/teamrustd.wasm" -- krab
    stage 564-mira cf4bb62064f23532593a6546ff26348e3e685d18bfaa4166cd5c82d37f7a7f06 wasmer run --offline "$root/guests/teamrustd.wasm" -- mira
    stage 565-runtime_script 29454859cc0f2cb9c1f151278921203f74cc25a7c7734561a967065ddef55d49 wasmer run --offline "$root/guests/goteamqruntime_script.wasm"
    stage 566-goo 6e3f9762623a4ea07f609a2c4b8517639ce58519484581e8d5e38bab761bda77 wasmer run --offline "$root/guests/goteamqgoo.wasm"
    stage 567-kal 3fcb83bc5ad743c7c45453b1d4e643f08f8c66ae7f93d890a0ff7b4713d10883 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjskal.js
    stage 568-encap 7b644cd7d1bf2b78bb2902431013c16dfa56efe4d243a4529cab40be9566633f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsah-encap.js
    stage 569-rill 14bbcb5f3cbd2edb7198e3553a934c4184c5d6b24babc5f3fe96a3ede7b85ba8 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsi-rill.js
    stage 570-topm 065abb74d452e0cd03e213c67f3e7b0d89e9bced9fd9cd360c6d1a35f77299f0 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsat-topm.js
    stage 571-gloob 511c87426d291df75147cdc9ade70c6f13a57e635df0103a0de25d17a5786cb8 wasmer run --offline "$root/guests/goteamhgloob.wasm"
    stage 572-nickel cade11cc647500da5177086c554f95145504c0978c4b8335eaf4724659095a08 wasmer run --offline "$root/guests/teamrustb.wasm" -- nickel
    stage 573-prose 5820b754686fafd30297a08afb4c61228e0da128609297d9e6709d07cfd4df9e wasmer run --offline "$root/guests/goteamjprose.wasm"
    stage 574-jisp 8597e71b12e4b709054638bc34da2688a43b58cb8a87ebd8d53e07aa2de6c4b8 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsjisp.js
    stage 575-taulang d671a1ae68fc05b604fab4a44c9b4500e1526269f8c140c1febb49d90c253710 wasmer run --offline "$root/guests/goteamactaulang.wasm"
    stage 576-lispy b0dd7375264b566cb8acea6003052e3ae610a450cd1c76f85cd8209d6b240718 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjslispy.js
    stage 577-bip 9aef70b26016ede97586d9c30c337df1508a8ab1894a38756d08d761ccdcd0ce wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/bip.js
    stage 578-m4 8a90eae1750d902e130fe5ea0cf2e57f783ec6b3e43fe70fb2cba9bcb2810180 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/m4.js
    stage 579-tova 22c0fe5dfd116c0f189d7cb7e9684b706821aaf345d253380f7c4a93878c28ee wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjse-tova.js
    stage 580-bangla 63905d4180457d14dda852f2a5b54c02eee76f8980e2e09f3fd4b49da0a6e3ea wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsg-bangla.js
    stage 581-wabun 2764ff7760590ff04dde9a8d1eb1dcbd5587f553082e9d716c4ba88c5d068d9f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsj-wabun.js
    stage 582-milktea 90ba3a289aa7198ac9006bb7fe25906d528c34490235f9dfd6effc1047b89483 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsi-milktea.js
    stage 583-shavenscript bad9e5bcb202748ab25623eb03235bb8e599c820bcc4cad31372a2dd12f7b256 wasmer run --offline "$root/guests/teamrustab.wasm"
    stage 584-alipp 9ac3322d8db2602f2513548e7a1bb72c0bcdeb3bf6631e8378439b9e336de26d wasmer run --offline "$root/guests/goteamualipp.wasm"
    stage 585-geats 5950a2d3176959a6a2a0be955fe4ca0203fa522123f151df26285816d07704fd wasmer run --offline "$root/guests/goteamtgeats.wasm"
    stage 586-minimum 2e1928a507cacea3e901f3245047f2dcbc5b8c44e7c326d53ba10b98bb0bb916 wasmer run --offline "$root/guests/goteamtminimum.wasm"
    stage 587-deva 21137e67de264ca9e0aea05962d8b77c020a307eb3d74aaf35715a048c28e5b1 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsg-deva.js
    stage 588-fennel e31af73d5927c9a1356a521b2a9c35844f70aa6d606e17c4bb1aebc3a5ec01a9 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/lua.wasm" -- /tools/fnl.lua
    stage 589-ecnart c833ac4ce1f98fb25e6e38d32c2b771aa10fddeabeec1d900473ff5877a5a403 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsaa-ecnart.js
    stage 590-qarkegs 8615e4350114270cbd745a882b38af44dc17581c5c1323015ef7b87bfd212f2a wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/qarkegs.js
    stage 591-royal e6eadcfd44b7cb248f39efde2cd7371cbefc677c03ea32419f4e973f0b39b4bd wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjso-royal.js
    stage 592-laconic 5cfa3fe315fdcf10c29760b482fb186833e28cff673b1fe12e982a72bae4088c wasmer run --offline "$root/guests/teamrustbf.wasm" -- laconic
    stage 593-textwrite 7939ee680696ec84ace1dc37c89257fd7ba6ce8166487575eb6484b74d380083 wasmer run --offline "$root/guests/teamrustbf.wasm" -- textwrite
    stage 594-lep 2453f326f9446dfc8a6d2c3bf469b19dc27d3a956363dcaf359ece3474eabd6c wasmer run --offline "$root/guests/teamrustbf.wasm" -- lep
    stage 595-euphrates 8ae60f87ba36f6f2136ea4fda7fed2676a5a007982e6ee1704692aaedde5b960 wasmer run --offline "$root/guests/teamrustaa.wasm"
    stage 596-xur 011dcad449e9047f5b0a842d8df59e753c56970d7c6f8c47d7c25848bdd2cb6b wasmer run --offline "$root/guests/teamrustah.wasm"
    stage 597-owo 0e4565786beb34d42852b8c3f3e4359502572ac1024e19e1f9ec6f50dfab1923 wasmer run --offline "$root/guests/teamrustak.wasm" -- owo
    stage 598-abyss 1d8ecc0a42e90df898e0669b0bad6c912e585ea6a9f98b1c83b62aa808ec2801 wasmer run --offline "$root/guests/teamrustbk.wasm" -- abyss
    stage 599-rivo b23d63ac755a016194108402fab444d563178fbb49010c6b0a966f6049472ea3 wasmer run --offline "$root/guests/teamrustbj.wasm" -- rivo
    stage 600-heh a5528fda6e525881f6647f79322ab1966922ee6cc3c247c441c4579dc24c0e5d wasmer run --offline "$root/guests/teamrustbj.wasm" -- heh
    stage 601-qalam f2c2de3698d98b0f9c39a1f93d4dd6fc04ddb0fb0d20220694a3aa81ce146a93 wasmer run --offline "$root/guests/teamrustbw.wasm" -- qalam
    stage 602-loft e79d8f20b025c68eff8c574e9af1a9b4c515a54c9865f31c74ae333cecb05a4a wasmer run --offline "$root/guests/teamrustbl.wasm" -- loft
    stage 603-gx 0f7ab4a707fd1afa660f6d6ce9f288544ad0472a63514ffb4b97cce59eff372c wasmer run --offline "$root/guests/teamrustbn.wasm" -- gx
    stage 604-caternary be23bc5ba065130256c158c6e8be679a5b7d53dd5ec46815cf441076116b65da wasmer run --offline "$root/guests/teamrustbr.wasm" -- caternary
    stage 605-stap c0ef6e655e419424b27eff622d715af53c9d5ff88b4bb89aca41518a246020f5 wasmer run --offline "$root/guests/teamrustbt.wasm" -- stap
    stage 606-reqexpr a1027c6ae28eb999a66db62def38b3ead2e9fdc8b91df3d80661bbd30efb5a90 wasmer run --offline "$root/guests/teamrustbl.wasm" -- reqexpr
    stage 607-tenon 5955c471e5f6176ebc99f6eb672426398fc80f160b5fc739dde365ea641052f8 wasmer run --offline "$root/guests/teamrustby.wasm" -- tenon
    stage 608-yeslang d1d5af7c73edbd986cdecc7454585560453c18c27d417d39f2c4766aa963cc67 wasmer run --offline "$root/guests/teamrustby.wasm" -- yeslang
    stage 609-blots f31d92778a467ce9cc3cc39d9a33e937f15743d49aa1a5525ccc2d4a234c362d wasmer run --offline "$root/guests/teamrustbv.wasm" -- blots
    stage 610-bitsyscript 6152dd6a46bffe60836432dee3846aa51edb250dd332814d3f6255801fb60ac3 wasmer run --offline "$root/guests/teamrustbw.wasm" -- bitsyscript
    stage 611-zenexpr 9c04dcee512d6aabc7dfeb569b4bdae27709c247fe3d889d118918064fafc8a0 wasmer run --offline "$root/guests/teamrustbv.wasm" -- zenexpr
    stage 612-rustscript 6fa240a52fd7b6cafdfbba45b0ee0ec44bfbf93409bbfcf54ccb6bde8caded8a wasmer run --offline "$root/guests/teamrustbs.wasm" -- rustscript
    stage 613-ahk 488d79fedda8f7e59391251c1160320493a90cb9436bf89698f2be1ab70200c6 wasmer run --offline "$root/guests/teamrustbx.wasm"
    stage 614-skillet b9324bd4d974e76d119afaf125dc31b4d03d334d3cb14332a8dfe2e1d8cb6d1c wasmer run --offline "$root/guests/teamrustbs.wasm" -- skillet
    stage 615-ile 5476f855b9db1cc21abd6ccb5c834f60b585d362371e7094fae356a33fd4b0c6 wasmer run --offline "$root/guests/teamrustbl.wasm" -- ile
    stage 616-lang f036bc610d94b138a51991ec5a3eaba8b55ff87733fdf34daa9f10bdae91f22b wasmer run --offline "$root/guests/teamrustbr.wasm" -- lang
    stage 617-roost 527e67986b41021050473a474a7b5bdbb343bd2cfc50bf7d63aa83ef5a626a97 wasmer run --offline "$root/guests/teamrustbq.wasm"
    stage 618-rail a4b5b7b368b22f934ec376ec08753207e97e487cdce09c23df61be015ad9a674 wasmer run --offline "$root/guests/teamrustbt.wasm" -- rail
    stage 619-diatom 380759bd42195e5159932b9b46487f1afe29bdb2f5de9cf4d92ccd3a1e5e42d9 wasmer run --offline "$root/guests/teamrustbn.wasm" -- diatom
    stage 620-adana ce3c8b841947695298f652998b5c95db084eb3513a2ce8b24f73ba172ea2bfae wasmer run --offline "$root/guests/teamrustbm.wasm" -- adana
    stage 621-mumu 0000edcd182f566d67c2ce1b9c746924763bc6562b7dabb64f568d5105a5fb8a wasmer run --offline "$root/guests/teamrustbm.wasm" -- mumu
    stage 622-alchemist 015684c798dc19847491dd7e4eff1b64c2c937ec900c3d24754dccb5ad5a259d wasmer run --offline "$root/guests/goteamaealchemist.wasm"
    stage 623-sql 2816eebe5eb1c29ae9c15c21c4c16e2c7d8e3918135fe51960fbebd919209a46 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- /tools/sql.py
    stage 624-one_i 1b562de2c86f55db38ce7253344ab39e47908bec319fa62ab82e4b9576faf558 wasmer run --offline "$root/guests/teamrustam.wasm" -- one_i
    stage 625-onlang 6477a78a8219dda469544f7f378786970c3d3d170db395160cc8409a14f11424 wasmer run --offline "$root/guests/teamrustae.wasm"
    stage 626-yoyo ab67ef84ea8dd46d021879e3ece6ae5ced3d30d64620291121632384f13925e2 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjst-yoyo.js
    stage 627-arn 9c45e8b706d65065dabfc3d913a0c02b1efea6949247bd0e118b5c7a3f2d7681 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsn-arn.js
    stage 628-lsl d7130312200a6186d41348eef3958796ee3386ab78a3ef63b71723de334929d0 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsb-lsl.js
    stage 629-motoko 5ed431b0747f0fc9a145cdb9a06d07dfeae66013ffad178373343a0b6da16b48 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsmotoko.js
    stage 630-ed 97d4f892b76e9e1a846b395060ba408dcb843bc33ef8c6f9adac980641757c5b wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/ed.js
    stage 631-basin 2653351b875e777a9d703e51ae765dc01abcc96cd7fd77f54e44891ec84fb4a6 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsh-basin.js
    stage 632-genz c6f99a30c025a8aa6db3242ceaa53da0fdec618ae6943f8683f00b738a3538a5 wasmer run --offline "$root/guests/teamrustd.wasm" -- genz
    stage 633-shark 40853fcd816c25a8091586d31ce31d8d3a5080101a694ae765cbeacb41fb1792 wasmer run --offline "$root/guests/goteamaashark.wasm"
    stage 634-sakera 8bbdd9aeb2220eb42d8b028dd15f5963ead77bc718cf1d30a9395d15e1f008b9 wasmer run --offline "$root/guests/goteamaasakera.wasm"
    stage 635-luar 7b8afdb374a0144ecdd8f00eef3e269d8e87673b3550c5ebc58f030dad506f12 wasmer run --offline "$root/guests/teamrustd.wasm" -- luar
    stage 636-robinpath e43677f81dc6fa395b5ca824447ee32a8beeb18ae21dbc6fbbc5223dea96d05a wasmer run --offline "$root/guests/teamrustd.wasm" -- robinpath
    stage 637-beez afee75088b156b0f8e8665b9ada211d1296b0ed62ee04b4e3efcb2336fbadc4c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsb-beez.js
    stage 638-insitux 34622f0fce1880fc9e6928288752ff7aa44a5f3ecc4e922e3a3c6c65a64b8e28 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsb-insitux.js
    stage 639-trivial c8b1347cd9f5728c167c1bc9a2a5d2972222540cf571b526bffc9fb65a85df64 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsal-trivial.js
    stage 640-bamboo 684c2beccaabc1c79a64ac7385d1e4561ce754775c542f7ac65f20c038d7c542 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsb-bamboo.js
    stage 641-starlark acc2267f2de8bb3835df606daed11a9549653b449a083e2317032ba0fca28579 wasmer run --offline "$root/guests/govm.wasm" -- starlark
    stage 642-jumplang f633142885e95f2d8f9fffc9e1005bc8ae398e0246765858c5f3a5de5cb2a623 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/jumplang.js
    stage 643-evalit b8bec2c42e6b60497ae005e999bf4af9cfe4d4477ee1da2e272dd67608403a6b wasmer run --offline "$root/guests/teamrustcr.wasm"
    stage 644-three_x 68b57ed370252fec9188298d5b32d8cef8d7bc7c8c5647b386581361050b25e9 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py three_x
    stage 645-smpl 62b5bf82ce79ff85ff744cdaa9d6673bf7c7c744abace4f2cc21537ff9d394b6 wasmer run --offline "$root/guests/teamrustcx.wasm"
    stage 646-moss ceff25e82b9b8fb5f2045d3e565358499322c2c2c560e0a8b1211b6b705aac82 wasmer run --offline "$root/guests/teamrustcw.wasm"
    stage 647-farmscript 445bef13c158476483fe1fed35957021906d00582124508396446dba5ab38f9b wasmer run --offline "$root/guests/teamrustcu.wasm"
    stage 648-codyscript c34f83b82fea2cc6dbb1a3f8b9792fe6c8a291ff42f3113eaf14bd4b97ad1f09 wasmer run --offline "$root/guests/teamrustcv.wasm"
    stage 649-stacked 8cdb2db69447d3230dca1b349eef5a9011330725a090810a2f2f7a0279d81109 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/stacked.js
    stage 650-tokay 0de918cd9cdd5afbe8c2283f8dae41c76722bd6bc6497e63317fcda695857adc wasmer run --offline "$root/guests/teamrusti.wasm" -- tokay
    stage 651-stacky be161f8f0fd71ca3c9b634bab75edbb900f7bae1ec81ebefdbc98d6c0bc94b15 wasmer run --offline "$root/guests/teamrustac.wasm"
    stage 652-yum ab493fca756507fbc55bbbecacc83ec722b4d01e5b1976eb51d2c2e890cb2693 wasmer run --offline "$root/guests/goteamjyum.wasm"
    stage 653-comet 804c7ab5cb1e6f47535c9efb04f47f4022983799cfa4ef1f9b03235b714de052 wasmer run --offline "$root/guests/goteamdcomet.wasm"
    stage 654-datalog 21a2329d1a6cae82e2932b32964f93e4547a1c89eae02f730da7fb3f2c48eb9a wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyhost/main.py datalog
    stage 655-animal c002bf294199c8e3b63b54c99636586b2a13ebcce35fdb7be830d195379849ef wasmer run --offline "$root/guests/goteamfanimal.wasm"
    stage 656-lissp 41334bd1469a63b6bd7cb1a5f2a982256c45c1a77c879e789f7dbb43bfe4a6af wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyhost/main.py lissp
    stage 657-chef 6ff650b4f099b46ea1254a5280d3be2a1d9ac1fc527d520254f02c4dbd72cdb6 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyhost/main.py chef
    stage 658-kolang ff1c9bd643826e9bdf4b80c6ff6a1f4a7685949b40c349c0ab21ff3708ebb389 wasmer run --offline "$root/guests/goteambekolang.wasm"
    stage 659-daad 8acf83bf238ea148f229a8a40a952030539ad09adce9fd828d3dd1506d89034b wasmer run --offline "$root/guests/goteamatdaad.wasm"
    stage 660-zhscript 9557607162155cfe600b980bb481c15eddc54b805f881f59a9a92aea02829f5e wasmer run --offline "$root/guests/goteamaszhscript.wasm"
    stage 661-fscript b885530fa27990d6165fc61d14f0e7061369ad9130ca652ae0b3e13ef93213ad wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsb-fscript.js
    stage 662-rainbow cfbc17ca5b4c058250fba1ba345e2040208f977a8a1b74f7daf8bc12a4e2ecea wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsaq-rainbow.js
    stage 663-tide 0e68bf48c1502278dc99c1e1f47091b9820b1760468b7129cd1c1946cac5dacd wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsb-tide.js
    stage 664-functasy f4f978fa0660c2560e16a456de8852d257a4d1272bbf0694a002deef9906be63 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsas-functasy.js
    stage 665-verdict f7225f7dec9348b13080783bc1b72c41ec6d41a970397064eb82113bf53a7443 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjst-verdict.js
    stage 666-functional ac312c090cc162bc60c806fc2cda244a843076581151e3dc23ae8515cacf9446 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsar-functional.js
    stage 667-yas f0e57f18ca4748fa297064183020ee2058d72d24ee8cc3e108bae07adb6fced1 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsh-yas.js
    stage 668-conso 50aca7f854b7eb049a21669cdc92468b4860512614ac04a3ef3b628e35b0ef2c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsg-conso.js
    stage 669-icon e77553b095bb95085964551cd9c66ab50957194d7817012d2d4ea7166eb0a1fb wasmer run --offline "$root/guests/goteamakicon.wasm"
    stage 670-xpr 320525640cef47e84c711ba262f12b6f932fb42cd7cad50e44ef7b661626bbe3 wasmer run --offline "$root/guests/goteamaixpr.wasm"
    stage 671-argex 0e86772583161d4b4d011cbd3917140d8761b24b721b714321b14754021826ca wasmer run --offline "$root/guests/goteamaiargex.wasm"
    stage 672-meet 12fe9ee049a8e5c42ae4fc01d995740e6ba71c92d14153de48f4dce43beff033 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsk-meet.js
    stage 673-breeze 9ee6963c9031d5a6aa9b4dfa240999003d6d880ba26cfafea0c4dda55ae962b7 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsf-breeze.js
    stage 674-formulang db8cbc95689e31204bcc5417408ec515175527b40419c49dc6a8aef3260e1be3 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsh-formulang.js
    stage 675-io 7f3ade67368b90d7d3d2622dcd3b127ab5f0bcdc45e77ce5e81c5dff3a5d3da4 wasmer run --offline "$root/guests/goteam.wasm" -- io
    stage 676-ugo 5cdeff62a827f925ea17a908b2780da47eb773222a93b8d9d3e8feea75ccd2f4 wasmer run --offline "$root/guests/goteam.wasm" -- ugo
    stage 677-stackflow be6493a601bf564915d52b0391bef30a1703e40a698f129fb6ecdeabd12ae3e6 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py stackflow
    stage 678-forbin 5c80bd9ac38078c63c80dc82c705ae7824ff59854b8b91885478f7030dcb874b wasmer run --offline "$root/guests/teamrustu.wasm" -- forbin
    stage 679-fission c08a3ca7c72abbac68d7a8c8e43cf6ab35c956d81d83aa677a0994bf77738d94 wasmer run --offline "$root/guests/fission.wasm"
    stage 680-roop 0dff9189576982d1a4d06e19994b9b28aa10c9daed206ad9fe445b6862d02b36 wasmer run --offline "$root/guests/roop.wasm"
    stage 681-dstack 39c9594acebe0c49a8912b898a12376ef0b5e7a13fc1782e9c41778f1435b070 wasmer run --offline "$root/guests/dstack.wasm"
    stage 682-muriel c50a6265de1e5324ac386947c41759b400397d0fabb3fd24dd343ad465f5c602 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/muriel.py
    stage 683-syms 0c1f0de5e82c2c94e1dc0a1e90188e0db140508b51784e945eed15376df3b828 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/five/go.py syms
    stage 684-klein 3d947fd7471e4558fae89448c1d6a2c2166dcc50120d95b1bf154fa97f1a7a79 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/five/go.py klein
    stage 685-pylons 6ce11c09f71141ff365ccb67f66b623580291b93e21f152ffee1c9f867b7e84f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/five/go.py pylons
    stage 686-jellyfish 6f011ef21f865f3ec7dc5ce3812d0c9597d4fb8791fc05cd2a595c75a2700b49 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/pyfour/main.py jellyfish
    stage 687-dodo aaaf9a782fd0399cd99d21f3f7cc3db695d0e3e0abf62f34b8ca9befd34f39f4 wasmer run --offline "$root/guests/goteamavdodo.wasm"
    stage 688-ludwig 10252d99f4bb97e594c29b5937df1fb242d9de39722d6f1c6b005ab3008ee2d9 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsk-ludwig.js
    stage 689-soros 242aa12ac9c8ace9a516975300c310dbfb2d613e44efae063bd3c07471c92390 wasmer run --offline "$root/guests/teamrustk.wasm" -- soros
    stage 690-wet 630c7523a8bd2344f2daf82a6457920c4024a3452a67ab75815ed8b4c9248c4f wasmer run --offline "$root/guests/goteamhwet.wasm"
    stage 691-jsonquery 3bff837b44cfc008aa69d503840a3991977737a8bada38cac3c5b7f3628cb35d wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsjsonquery.js
    stage 692-abs b32ad807f224b0e9dba11584fc4923bd3da085cc4cc4e0ab0e10aaf226ca4b03 wasmer run --offline "$root/guests/goteam.wasm" -- abs
    stage 693-bifunge c6fe9d042aaf4dbab367d31997a8cad1d409d6f2e72c0ceaa421acd4b148c210 wasmer run --offline "$root/guests/teamrustw.wasm" -- bifunge
    stage 694-goal de5d7f93bdfc9cf4933df3cca262f832069f91ed93fe17244037de180776639a wasmer run --offline "$root/guests/goteam.wasm" -- goal
    stage 695-numbat 8cd07c41d17f04b17c65a70f710935e2a6995f07f0a5367608aa9daf276066bc wasmer run --offline "$root/guests/teamrustb.wasm" -- numbat
    stage 696-yoru 80cc6074d89dc127071c37b9ccd086e3097af17feb092dbc0c6d89797c51687c wasmer run --offline "$root/guests/goteamryoru.wasm"
    stage 697-weft 9d01578665460189592e30a8d5fd988ce06251d53ad87e0c9a15ee6eaddf7eca wasmer run --offline "$root/guests/goteamrweft.wasm"
    stage 698-radon 1a33ef09e29daf9a569c1f45f52d27eca4669eb64596d11a904f14a6961c05bd wasmer run --offline "$root/guests/goteamaoradon.wasm"
    stage 699-alka 80a0724eec76715128cd01e15ebe37f31914c48f2d35551f70569bf7ffe45abc wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsl-alka.js
    stage 700-movejs 138ff9daf794a105269d17e9fabdc08fe390e9d68c30ea8cb2fc32c0563473a4 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsmove.js
    stage 701-unsquare 6b394aa5fc4de9fa288dbbcd657c9c118fd5d9e8eccff03f772f5e426e8b75f3 wasmer run --offline "$root/guests/teamrustw.wasm" -- unsquare
    stage 702-fim 5b73f438dfea76d47a6c05cb6e4ebfc08e0c97a5cd1cf966aac44d421ada4d3e wasmer run --offline "$root/guests/goteamabfim.wasm"
    stage 703-kwe 1e652086cbe7b1df5f60e2becf453aafdf86dc51cb68376818c927ab7a299806 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjst-kwe.js
    stage 704-hank 5d6451458372894e68923d102b387485180fea00b2a9e837479e74ced2be7d07 wasmer run --offline "$root/guests/goteamzhank.wasm"
    stage 705-dao 20048725670236a763b2bda8c02080240ac805fa4d81e0eedfe8b9b2487ffbbc wasmer run --offline "$root/guests/goteamxdao.wasm"
    stage 706-hangul 0199ad283e8eef32aabed8a12e71c727ddeed34e226a9c7f1cd75c8b660eb21a wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsr-hangul.js
    stage 707-seclusion 8a2b9f21f372c5daab75ea2bc8aaae876e7c8dcd6a2c5ecba5445c4feb0852b0 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsab-seclusion.js
    stage 708-arkana 5b55893b6c7b29c62d8a1213862a28d54f5e282a109e1d8bdf49c1df717d5a36 wasmer run --offline "$root/guests/goteamacarkana.wasm"
    stage 709-kusmala 19b9df0f89b6ae2029755656bfa880e78d43596f662c574aa9e0dc4e03978b18 wasmer run --offline "$root/guests/goteamackusmala.wasm"
    stage 710-bare 927d57554be10b516430ec492c251b080855985d17efbfe1159f3f87ea55e96c wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsp-bare.js
    stage 711-novi 77a36b5f9e54fb09ea3b8f4070e4e093d0ff2da4c4e112f8ffbe7833a440fce6 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsp-novi.js
    stage 712-candor b976ee4ddc1db1f2af88a4aff8fcadbc379ae3afbc827426dc805015a0d63a6f wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsp-candor.js
    stage 713-nocap baf9c2c8aeec5e3ccce1ee714bfa0b9866bd14ffffbb46c37fbeead0551c7ff5 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsp-nocap.js
    stage 714-ahadu fc0493333ccc563e45a2bc3312aeceaf6f72d21780109b711421b0bdb07eaa11 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsb-ahadu.js
    stage 715-faby 12c7dad7158b3108a5b774c1e3254727881fd1d36cd3cb0d7bbb9655461ea398 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsf-faby.js
    stage 716-rapira 0158ebeb1b6224cba716fddfc11d8f012fc7c1aaaf942fc57706260b12460ec7 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsg-rapira.js
    stage 717-wenyan 3e103dba8b7213758787748b74e4f88af919cbdde49e050a4db3a9e42c061562 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsb-wenyan.js
    stage 718-nadesiko 3cb2d7b2c0217b9d56b0d86a0ca7bfdb811e1d3050762d6d4938b9f1136ff7f1 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/nadesiko.js
    stage 719-spl a1b28d95f746868a60fcdc85454daca6c2b837ab11996c88b365eefa314daace wasmer run --offline "$root/guests/teamrustj.wasm" -- spl
    stage 720-lox da93c8e9e0f3ffa98f506ecad1d68b2d39c35cacfea1dc5873d2d35afee2c61d wasmer run --offline "$root/guests/lox.wasm"
    stage 721-wilkes c4668f57a8a14f49d78a041686d7cddf7d2d0da0e61abcb2a124ee85e0e7def6 wasmer run --offline "$root/guests/goteamauwilkes.wasm"
    stage 722-pisc 611d8808a306f42888575dbbebf57165ab44036a9b1707f89528286c20f75760 wasmer run --offline "$root/guests/goteamavpisc.wasm"
    stage 723-liber a453fde3827cae41015566ec6e9738c4dfa85f46ed315a0232b23f3c2db39112 wasmer run --offline "$root/guests/goteamauliber.wasm"
    stage 724-owlexpr 49cadafb337263c228be56dcac993f8d9536d9012dc943ac0d0a9c4e74f0e646 wasmer run --offline "$root/guests/goteamaiowlexpr.wasm"
    stage 725-qiushiyan 6808823964c769d48951c99ef2e8d1538e6c83f857f2a279460a441c315a3cfc wasmer run --offline "$root/guests/goteamaiqiushiyan.wasm"
    stage 726-gs 1dad5e455c141749d20cd8bfc434380a9aea0e6004acfc19f328d8b98bc944de wasmer run --offline "$root/guests/goteamaigs.wasm"
    stage 727-setly aa3fe2a84ab7b6ecae63fcf2047c1f7dee2124663d3dfd27b157b2d8b6c83702 wasmer run --offline "$root/guests/goteamajsetly.wasm"
    stage 728-postscript 6f4e8082bc6817539b45e3e4eea603b0d548026feab43aea9fbded0e9e8e5d30 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- /tools/postscript.py
    stage 729-dc 96ea3ce3efd3d73b82a050be66f194979c604a0bd67f94972e3e331950c3db15 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- /tools/dc.py
    stage 730-tengo ad8bf5f7ae3a7413576d9b3ef6660e6321d6b4925323c866f95cbdb543423ac8 wasmer run --offline "$root/guests/govm.wasm" -- tengo
    stage 731-phoenix b4710c39f26295373f3b1572db1865baa5ed07d832e54085928a3335a79cbc85 wasmer run --offline "$root/guests/teamrustbo.wasm" -- phoenix
    stage 732-stisp 7f69d49aca9a0f0a8a91862065dcda1cb73a75482038ee93ff632d3b963fc7c5 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py stisp
    stage 733-six_five 9be4e427b26e7a1d4fc82f909ee7a07c1560ad3e2e160da58777fa627c2b76d4 wasmer run --offline "$root/guests/teamrustn.wasm" -- six_five
    stage 734-gfl aac963892f14ec2c1246e36255df484be5a02ee3aea0039abfc902518568b47a wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsu-gfl.js
    stage 735-goto 7fc2d59a430447471868b5d0c714efdaf4093c85cab91f734a0b884bdc5cd9b9 wasmer run --offline "$root/guests/goteamdgoto.wasm"
    stage 736-expr 2a7246f5a8b417e53ba7b71d4e2e3601e43884a9eb72d1202c0b0f508466878e wasmer run --offline "$root/guests/govm.wasm" -- expr
    stage 737-vtl 104a109c0afe1b1343998771ace1f7a1fef89e770c8148f70e7c25abb61d533d wasmer run --offline "$root/guests/teamrustbu.wasm"
    stage 738-sendstuff eb301fd990d554f1d0a8e22be1ef9741a80b0473537a94e6e548c238cdf76311 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/python.wasm" -- -B /tools/esohost/main.py sendstuff
    stage 739-jq e7c8fdf95d507462fdf8c04f9d429f82b15a1fdc303884e796c7d0a14984b26f wasmer run --offline "$root/guests/govm.wasm" -- jq
    stage 740-coda 54ce97dbd93a8dee4a343578771d9ed083a3108fcea108c340c86177d6c20599 wasmer run --offline "$root/guests/teamrustbw.wasm" -- coda
    stage 741-graf 015fdb4865d186726e908eba6874073f8da3c02378dcd8e1588a997834141186 wasmer run --offline "$root/guests/teamrustl.wasm" -- graf
    stage 742-fiss 08c0523dd693e9fb57d98564dfebdc4b3b3543dface5323ea2c34910217cc8de wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjst-fiss.js
    stage 743-hydro b62dff83b5837f05ff48719e820d197601d45a3766e77776307ed93bf4b9d4a4 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjss-hydro.js
    stage 744-daydream 877f270ed984f6aa223c46428886662e05fdfdbaf01d7f7780098941159ce819 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsac-daydream.js
    stage 745-entropy 269e0695d0e1773515c4519ce4594c864dc5acefb97bc324478ef23967c36cf6 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsx-entropy.js
    stage 746-teak da1187f6f1ca6065d0a881611e770ef2e302eabd444001fb9c89e3857631aa92 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjsc-teak.js
    stage 747-engo c3165de6abf19d98cdec53694df4708dd345bc75c918acd0dbeccedf804f0fd9 wasmer run --offline "$root/guests/goteamjengo.wasm"
    stage 748-uguisu f8b69eaf1bf5f775c80bd094e8441dae3c6da8a3000f0b6f4c642a8e8fbbfb39 wasmer run --offline --volume "$root/tools:/tools" "$root/guests/qjs.wasm" -- --std --script /tools/teamjse-uguisu.js
    stage 749-js 8782dbaf02b4e9228ac214b8d6d1cae45df4998c6bc23a51ace1ebf7ccfe55d4 wasmer run --offline "$root/guests/qjs.wasm" -- --std -
    stage 750-grass 8cef17575b36c62863f9c0cd5c58e95c4e784a1bdc81ac00ea3e25f773ab4ad8 wasmer run --offline "$root/guests/grass.wasm"
    stage 751-brainfuck c1ab71548ccbbc60911fa670906fea265c1b147de55dea62c50ad2b41b74cf99 wasmer run --offline "$root/guests/brainfuck.wasm"
    cmp start current
    printf 'PASS lap %d, 751 stages, 189745 bytes, c1ab71548ccbbc60911fa670906fea265c1b147de55dea62c50ad2b41b74cf99\n' "$lap"
    if [ "$laps" != forever ] && [ "$lap" -ge "$laps" ];then break;fi
done
