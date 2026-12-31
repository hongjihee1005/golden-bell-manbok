// 사용: GBDEPS=/tmp/gbdeps node villainhouse/src/build.js  (저장소 맨 위에서)
// GBDEPS 폴더에 npm i peerjs qrcode-generator
const fs=require('fs'), path=require('path');
const here=__dirname, deps=process.env.GBDEPS||'/tmp/gbdeps';
let html=fs.readFileSync(path.join(here,'app.html'),'utf8');
const rd=f=>fs.readFileSync(f,'utf8').replace(/<\/script/gi,'<\\/script');
html=html.replace('/*PEERJS*/',()=>rd(path.join(deps,'node_modules/peerjs/dist/peerjs.min.js')).replace(/\/\/# sourceMappingURL=.*$/m,''));
html=html.replace('/*QRCODE*/',()=>rd(path.join(deps,'node_modules/qrcode-generator/dist/qrcode.js')));
html=html.replace('/*QUESTIONS*/',()=>rd(path.join(here,'questions.js')));
fs.writeFileSync(path.join(here,'..','index.html'),html);
console.log('size',html.length);
