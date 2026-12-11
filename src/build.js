const fs=require('fs');
let html=fs.readFileSync('/tmp/gb/app.html','utf8');
const rd=f=>fs.readFileSync(f,'utf8').replace(/<\/script/gi,'<\\/script');
html=html.replace('/*PEERJS*/',()=>rd('/tmp/gbdeps/node_modules/peerjs/dist/peerjs.min.js').replace(/\/\/# sourceMappingURL=.*$/m,''));
html=html.replace('/*QRCODE*/',()=>rd('/tmp/gbdeps/node_modules/qrcode-generator/dist/qrcode.js'));
html=html.replace('/*QUESTIONS*/',()=>rd('/tmp/gb/questions.js'));
fs.mkdirSync('/tmp/gb/dist',{recursive:true});
fs.writeFileSync('/tmp/gb/dist/index.html',html);
console.log('size',html.length);
