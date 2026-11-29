// 사용: node qr.js urls.json out.json  — 주소별 QR SVG 와 PNG(base64)를 만듭니다.
const QR = require('qrcode');
const fs = require('fs');
const [,, inp, out] = process.argv;
(async () => {
  const urls = JSON.parse(fs.readFileSync(inp, 'utf8'));
  const res = {};
  for (const u of urls) {
    const svg = await QR.toString(u, {type: 'svg', margin: 0, errorCorrectionLevel: 'M', color: {dark: '#16597F', light: '#FFFFFF'}});
    const png = await QR.toBuffer(u, {type: 'png', margin: 1, width: 360, errorCorrectionLevel: 'M', color: {dark: '#16597F', light: '#FFFFFF'}});
    res[u] = {svg, png: png.toString('base64')};
  }
  fs.writeFileSync(out, JSON.stringify(res));
})();
