// 사용: node docx.js model.json out.docx  (build.py 가 model.json 을 만듭니다)
const fs = require('fs');
const path = require('path');
const D = require('docx');
const {Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, ShadingType,
  BorderStyle, AlignmentType, HeadingLevel, PageBreak, Footer, PageNumber, ExternalHyperlink, LevelFormat,
  TableLayoutType, VerticalAlign} = D;

const [,, modelPath, outPath] = process.argv;
const M = JSON.parse(fs.readFileSync(modelPath, 'utf8'));
const L = M.L;
const IMG = M.imgdir;
const FONT = L.docx_font, FONTH = L.docx_font_head || L.docx_font;
const BLUE = '1E6E9C', DEEP = '16597F', TINT = 'EAF2F7', RED = 'C13A2A', INK = '1B1A18', MUTE = '79746D', LINE = 'E6E3DD';
const CONTENT_W = 9638; // A4 - 2cm*2 (DXA)
const PX_W = 605;        // 본문 폭(px, 96dpi 기준 약 16cm)

const f = (s) => ({ascii: s, hAnsi: s, eastAsia: s, cs: s});

function runs(text, base = {}) {
  // **굵게**, [글](주소)
  const out = [];
  const re = /\*\*(.+?)\*\*|\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({text: text.slice(last, m.index), ...base}));
    if (m[1] !== undefined) out.push(new TextRun({text: m[1], bold: true, color: DEEP, ...base, ...(base.color ? {color: base.color} : {})}));
    else out.push(new ExternalHyperlink({link: m[3], children: [new TextRun({text: m[2], style: 'Hyperlink', ...base})]}));
    last = re.lastIndex;
  }
  if (last < text.length) out.push(new TextRun({text: text.slice(last), ...base}));
  return out;
}

const P = (text, opt = {}, rb = {}) => new Paragraph({children: runs(text, rb), ...opt});
const img = (file, w, h, type = 'png') => new ImageRun({type, data: fs.readFileSync(path.join(IMG, file)), transformation: {width: Math.round(w), height: Math.round(h)}});

const noBorder = {style: BorderStyle.NONE, size: 0, color: 'FFFFFF'};
const NB = {top: noBorder, bottom: noBorder, left: noBorder, right: noBorder};

function boxTable(children, {fill = TINT, left = BLUE, border = null} = {}) {
  const b = border ? {style: BorderStyle.SINGLE, size: 6, color: border} : noBorder;
  return new Table({
    width: {size: CONTENT_W, type: WidthType.DXA}, columnWidths: [CONTENT_W], layout: TableLayoutType.FIXED,
    rows: [new TableRow({cantSplit: true, children: [new TableCell({
      width: {size: CONTENT_W, type: WidthType.DXA},
      shading: {fill, type: ShadingType.CLEAR, color: 'auto'},
      margins: {top: 160, bottom: 100, left: 260, right: 240},
      borders: {top: b, bottom: b, right: b, left: {style: BorderStyle.SINGLE, size: 36, color: left}},
      children,
    })]})],
  });
}
const spacer = (after = 120) => new Paragraph({spacing: {after}, children: []});

const BOXC = {tip: [TINT, BLUE], note: ['F6F5F2', MUTE], story: ['F3ECE0', 'B98A4E'], warn: ['FBEAE7', RED], link: ['FFFFFF', BLUE]};

const body = [];
let figNo = 0;
let olCount = 0;
const numberingConfigs = [{reference: 'bul', levels: [{level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
  style: {paragraph: {indent: {left: 420, hanging: 260}}, run: {color: BLUE}}}]}];

// 차례(쪽번호 없는 목록)
function tocBlock() {
  const out = [new Paragraph({heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun(L.toc)]})];
  for (const b of M.blocks) {
    if (b.t === 'part') out.push(new Paragraph({spacing: {before: 200, after: 60}, children: [new TextRun({text: `${L.part.replace('{n}', b.n)} · ${b.title}`, bold: true, color: BLUE, size: 22})]}));
    else if (['chapter', 'appendix', 'front'].includes(b.t)) out.push(new Paragraph({spacing: {after: 40}, indent: {left: 240},
      children: [new TextRun({text: (b.t !== 'front' && b.kicker ? b.kicker + '   ' : ''), color: MUTE, size: 18}), new TextRun({text: b.title, size: 21})]}));
  }
  return out;
}

for (const b of M.blocks) {
  switch (b.t) {
    case 'front':
      body.push(new Paragraph({heading: HeadingLevel.HEADING_2, pageBreakBefore: true, children: [new TextRun(b.title)]}));
      break;
    case 'chapter': case 'appendix':
      body.push(new Paragraph({pageBreakBefore: true, spacing: {after: 40}, children: [new TextRun({text: b.kicker, bold: true, color: 'FFFFFF', size: 18, shading: {type: ShadingType.CLEAR, fill: BLUE, color: 'auto'}})]}));
      body.push(new Paragraph({heading: HeadingLevel.HEADING_2, children: [new TextRun(b.title)]}));
      break;
    case 'part':
      body.push(new Paragraph({pageBreakBefore: true, spacing: {before: 600, after: 80}, children: [new TextRun({text: L.part.replace('{n}', b.n), bold: true, color: BLUE, size: 24, characterSpacing: 40})]}));
      body.push(new Paragraph({heading: HeadingLevel.HEADING_1, children: [new TextRun(b.title)]}));
      body.push(P(b.sub, {spacing: {after: 400}}, {color: MUTE, size: 26}));
      body.push(new Paragraph({children: [img(b.img + '.jpg', PX_W, PX_W * 540 / 960, 'jpg')]}));
      break;
    case 'toc': body.push(...tocBlock()); break;
    case 'h2': body.push(new Paragraph({heading: HeadingLevel.HEADING_3, children: runs(b.text)})); break;
    case 'h3': body.push(new Paragraph({heading: HeadingLevel.HEADING_4, children: runs(b.text)})); break;
    case 'p': body.push(P(b.text)); break;
    case 'ul': for (const it of b.items) body.push(new Paragraph({numbering: {reference: 'bul', level: 0}, children: runs(it)})); break;
    case 'ol': {
      const ref = 'num' + (++olCount);
      numberingConfigs.push({reference: ref, levels: [{level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: {paragraph: {indent: {left: 420, hanging: 300}}, run: {bold: true, color: BLUE}}}]});
      for (const it of b.items) body.push(new Paragraph({numbering: {reference: ref, level: 0}, children: runs(it)}));
      break;
    }
    case 'fig': {
      figNo++;
      const [w, h] = M.figsizes[b.id];
      const W = PX_W * 0.96, H = W * h / w;
      body.push(new Paragraph({alignment: AlignmentType.CENTER, spacing: {before: 160, after: 60}, keepNext: true, children: [img(b.id + '.png', W, H)]}));
      body.push(new Paragraph({spacing: {after: 240}, children: [new TextRun({text: `${L.fig_label} ${figNo}  `, bold: true, color: BLUE, size: 17}), ...runs(b.cap || L.figcap[b.id], {color: MUTE, size: 17})]}));
      break;
    }
    case 'img':
      body.push(new Paragraph({spacing: {before: 160, after: 60}, keepNext: true, children: [img(b.id + '.jpg', PX_W, PX_W * 540 / 960, 'jpg')]}));
      body.push(P(b.cap, {spacing: {after: 240}}, {color: MUTE, size: 17}));
      break;
    case 'box': {
      const [fill, left] = BOXC[b.kind] || BOXC.tip;
      const ch = [new Paragraph({spacing: {after: 20}, children: [new TextRun({text: L.box[b.kind], bold: true, color: left, size: 16})]}),
        new Paragraph({spacing: {after: 80}, children: [new TextRun({text: b.title, bold: true, size: 23, font: f(FONTH)})]})];
      for (const p of b.paras) ch.push(P(p, {spacing: {after: 80}}, {size: 20}));
      for (const [n, u] of b.links) ch.push(new Paragraph({spacing: {after: 40}, children: [new TextRun({text: '→ ', bold: true, color: BLUE}),
        new ExternalHyperlink({link: u, children: [new TextRun({text: n, style: 'Hyperlink', size: 20})]}), new TextRun({text: '  ' + u.replace('https://', ''), color: MUTE, size: 16})]}));
      body.push(boxTable(ch, {fill, left, border: b.kind === 'link' ? 'CFE0EB' : null}), spacer(200));
      break;
    }
    case 'table': {
      const n = b.head.length;
      const colW = Array(n).fill(Math.floor(CONTENT_W / n));
      colW[n - 1] += CONTENT_W - colW.reduce((a, c) => a + c, 0);
      const cell = (txt, i, head, odd) => new TableCell({
        width: {size: colW[i], type: WidthType.DXA},
        shading: {fill: head ? BLUE : (odd ? 'FAF9F6' : 'FFFFFF'), type: ShadingType.CLEAR, color: 'auto'},
        margins: {top: 60, bottom: 60, left: 100, right: 100},
        borders: {top: noBorder, left: noBorder, right: noBorder, bottom: {style: BorderStyle.SINGLE, size: 4, color: LINE}},
        children: [P(txt, {spacing: {after: 0, line: 300, lineRule: 'auto'}}, head ? {bold: true, color: 'FFFFFF', size: 18} : {size: 18})],
      });
      if (b.cap) body.push(new Paragraph({keepNext: true, spacing: {before: 120, after: 80}, children: runs(b.cap, {bold: true, size: 19})}));
      body.push(new Table({width: {size: CONTENT_W, type: WidthType.DXA}, columnWidths: colW, layout: TableLayoutType.FIXED,
        rows: [new TableRow({tableHeader: true, children: b.head.map((h, i) => cell(h, i, true))}),
          ...b.rows.map((r, k) => new TableRow({cantSplit: true, children: b.head.map((_, i) => cell(r[i] || '', i, false, k % 2 === 1))}))]}));
      body.push(spacer(200));
      break;
    }
    case 'spot': {
      const ch = [
        new Paragraph({spacing: {after: 0}, children: [new TextRun({text: ` ${b.n} `, bold: true, color: 'FFFFFF', size: 24, shading: {type: ShadingType.CLEAR, fill: RED, color: 'auto'}}),
          new TextRun({text: '  ' + b.name.replace(/\*\*/g, ''), bold: true, size: 29, font: f(FONTH)})]}),
        new Paragraph({spacing: {after: 100}, children: [new TextRun({text: `${b.en} · ${b.where}`, color: MUTE, size: 17})]}),
        new Paragraph({spacing: {after: 60}, children: b.facts.flatMap((x, i) => [new TextRun({text: ` ${x} `, bold: true, size: 17, color: i === 0 ? RED : DEEP, shading: {type: ShadingType.CLEAR, fill: i === 0 ? 'FBEAE7' : TINT, color: 'auto'}}), new TextRun({text: '  ', size: 17})])}),
        new Paragraph({spacing: {after: 100}, children: [new TextRun({text: b.tags, bold: true, color: '1F9D57', size: 17})]}),
      ];
      for (const p of b.paras) {
        const m = p.match(/^\*\*(.+?)\*\*\s*(.*)$/);
        if (m) ch.push(new Paragraph({spacing: {after: 70}, children: [new TextRun({text: ` ${m[1]} `, bold: true, color: 'FFFFFF', size: 16, shading: {type: ShadingType.CLEAR, fill: BLUE, color: 'auto'}}), new TextRun({text: '  ', size: 19}), ...runs(m[2], {size: 19})]}));
        else ch.push(P(p, {spacing: {after: 90}}, {size: 20}));
      }
      body.push(boxTable(ch, {fill: 'FFFFFF', left: RED, border: 'E1DDD5'}), spacer(220));
      break;
    }
    case 'route': {
      const ch = [new Paragraph({spacing: {after: 0}, children: [new TextRun({text: L.route_label, bold: true, color: RED, size: 16})]}),
        new Paragraph({spacing: {after: 120}, children: [new TextRun({text: b.title, bold: true, size: 24, font: f(FONTH)})]})];
      for (const [tm, tx] of b.rows) ch.push(new Paragraph({spacing: {after: 70}, indent: {left: 1300, hanging: 1300},
        children: [new TextRun({text: tm, bold: true, color: BLUE, size: 19}), new TextRun({text: '\t', size: 19}), ...runs(tx, {size: 19})], tabStops: [{type: 'left', position: 1300}]}));
      body.push(boxTable(ch, {fill: 'F6F5F2', left: BLUE}), spacer(220));
      break;
    }
    case 'qrs': {
      const cols = 3, cw = Math.floor(CONTENT_W / cols);
      const rows = [];
      for (let i = 0; i < b.items.length; i += cols) {
        rows.push(new TableRow({cantSplit: true, children: Array.from({length: cols}, (_, k) => {
          const it = b.items[i + k];
          const kids = it ? [
            new Paragraph({alignment: AlignmentType.CENTER, children: [img('qr-' + it[0].replace(/\W+/g, '-') + '.png', 92, 92)]}),
            new Paragraph({alignment: AlignmentType.CENTER, spacing: {after: 0}, children: [new ExternalHyperlink({link: it[0], children: [new TextRun({text: it[1], bold: true, color: DEEP, size: 18})]})]}),
            new Paragraph({alignment: AlignmentType.CENTER, spacing: {after: 60}, children: [new TextRun({text: it[2], color: MUTE, size: 15})]}),
          ] : [new Paragraph('')];
          return new TableCell({width: {size: cw, type: WidthType.DXA}, margins: {top: 100, bottom: 80, left: 80, right: 80},
            borders: {top: {style: BorderStyle.SINGLE, size: 4, color: 'E1DDD5'}, bottom: {style: BorderStyle.SINGLE, size: 4, color: 'E1DDD5'}, left: {style: BorderStyle.SINGLE, size: 4, color: 'E1DDD5'}, right: {style: BorderStyle.SINGLE, size: 4, color: 'E1DDD5'}},
            children: kids});
        })}));
      }
      body.push(new Table({width: {size: cw * cols, type: WidthType.DXA}, columnWidths: Array(cols).fill(cw), layout: TableLayoutType.FIXED, rows}));
      body.push(P(L.qr_hint, {spacing: {before: 80, after: 240}}, {color: MUTE, size: 16}));
      break;
    }
    case 'colophon': {
      const ls = b.lines;
      body.push(new Paragraph({pageBreakBefore: true, spacing: {before: 5200, after: 300}, children: [new TextRun({text: '한탕 HANTANG', bold: true, color: BLUE, size: 48})]}));
      body.push(new Paragraph({border: {top: {style: BorderStyle.SINGLE, size: 12, color: BLUE, space: 8}}, spacing: {after: 40}, children: [new TextRun({text: ls[0], bold: true, size: 30, font: f(FONTH)})]}));
      body.push(P(ls[1], {spacing: {after: 200}}, {color: MUTE}));
      for (const l of ls.slice(2)) body.push(l ? P(l, {spacing: {after: 30}}, {size: 18, color: '4C4842'}) : spacer(80));
      break;
    }
  }
}

// 표지
const cover = [
  new Paragraph({spacing: {before: 200, after: 300}, children: [new TextRun({text: L.cover_kicker, bold: true, color: BLUE, size: 18, characterSpacing: 60})]}),
  new Paragraph({spacing: {after: 200}, children: [new TextRun({text: L.title, bold: true, size: 68, font: f(FONTH)})]}),
  new Paragraph({spacing: {after: 400}, border: {bottom: {style: BorderStyle.SINGLE, size: 24, color: BLUE, space: 12}}, children: [new TextRun({text: L.subtitle, size: 28, color: '4C4842'})]}),
  new Paragraph({spacing: {after: 300}, children: [img(M.cover + '.jpg', PX_W, PX_W * 540 / 960, 'jpg')]}),
  new Paragraph({spacing: {after: 1400}, children: [new TextRun({text: '♨ ' + L.cover_note, bold: true, color: RED, size: 22})]}),
  new Paragraph({spacing: {after: 40}, children: [new TextRun({text: '한탕 ', bold: true, size: 30}), new TextRun({text: 'HANTANG', bold: true, size: 30, color: BLUE})]}),
  new Paragraph({children: [new TextRun({text: L.edition + '  ·  hantang.kr', color: MUTE, size: 18})]}),
];

const hstyle = (size, color, before, after) => ({run: {font: f(FONTH), size, bold: true, color}, paragraph: {spacing: {before, after}, keepNext: true, keepLines: true}});
const doc = new Document({
  creator: 'HANTANG 한탕', title: L.title, description: L.subtitle,
  features: {updateFields: false},
  styles: {
    default: {document: {run: {font: f(FONT), size: 21, color: INK}, paragraph: {spacing: {after: 140, line: 360, lineRule: 'auto'}}}},
    paragraphStyles: [
      {id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...hstyle(56, INK, 0, 160), paragraph: {spacing: {before: 0, after: 160}, keepNext: true, outlineLevel: 0}},
      {id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...hstyle(44, INK, 80, 360), paragraph: {spacing: {before: 80, after: 360}, keepNext: true, outlineLevel: 1, border: {bottom: {style: BorderStyle.SINGLE, size: 4, color: LINE, space: 8}}}},
      {id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...hstyle(28, DEEP, 360, 120), paragraph: {spacing: {before: 360, after: 120}, keepNext: true, outlineLevel: 2, border: {left: {style: BorderStyle.SINGLE, size: 24, color: BLUE, space: 8}}}},
      {id: 'Heading4', name: 'Heading 4', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...hstyle(24, INK, 240, 80), paragraph: {spacing: {before: 240, after: 80}, keepNext: true, outlineLevel: 3}},
    ],
    characterStyles: [{id: 'Hyperlink', name: 'Hyperlink', run: {color: DEEP, underline: {type: 'single', color: 'B9D3E3'}}}],
  },
  numbering: {config: numberingConfigs},
  sections: [
    {properties: {page: {margin: {top: 1134, bottom: 1134, left: 1134, right: 1134}}}, children: cover},
    {properties: {page: {margin: {top: 1134, bottom: 1134, left: 1134, right: 1134, footer: 560}, pageNumbers: {start: 2}}},
      footers: {default: new Footer({children: [new Paragraph({tabStops: [{type: 'right', position: CONTENT_W}], children: [
        new TextRun({text: L.footer, color: MUTE, size: 15}), new TextRun({text: '\t', size: 15}), new TextRun({children: [PageNumber.CURRENT], color: MUTE, size: 15})]})]})},
      children: body},
  ],
});
Packer.toBuffer(doc).then((buf) => fs.writeFileSync(outPath, buf));
