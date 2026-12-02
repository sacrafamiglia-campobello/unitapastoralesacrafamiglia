// Galleria "Primo giorno della Novena dell'Immacolata" (domenica 29 novembre 2026, prima domenica di Avvento,
// Chiesa di Gesù e Maria): il nuovo mantello della Madonna e il nuovo rivestimento della vara, la Messa
// concelebrata e la benedizione nei locali parrocchiali + copertina della card in evidenza.
const fs = require('fs');
const path = require('path');
const sharp = require('C:/workspace/social-image-generator/node_modules/sharp');
const SRC = path.join(__dirname, 'images', "Primo giorno della Novena dell'Immacolata 29 novembre 2026");
const OUT = path.join(__dirname, 'assets', 'img', 'gallery', 'novena-immacolata-2026');
// ordine: la Madonna col nuovo mantello sull'altare (copertina) → sulla vara col nuovo rivestimento → il mantello
//         visto da dietro (monogramma mariano) → la Messa → la benedizione → l'immaginetta della parrocchia.
// Ritagli: 4d6d9b8b senza il ragazzo sul bordo destro; e95ec921 senza il bambino a sinistra;
//          9891d5ab senza il chierichetto a destra (minori riconoscibili). Esclusa a17a7ed7 (doppione di 49dc2f40).
const ORDER = [
  ['d0969fde.jpg'], ['649c83a1.jpg'], ['e5263c95.jpg'], ['4d6d9b8b.jpg', { left: 0, top: 0, width: 1090, height: 1600 }],
  ['5a0ea598.jpg'], ['a9912439.jpg'], ['bcae25d1.jpg'], ['db9ac050.jpg'], ['895291ce.jpg'], ['49dc2f40.jpg'],
  ['e95ec921.jpg', { left: 360, top: 0, width: 840, height: 1600 }], ['ad158d58.jpg'],
  ['9891d5ab.jpg', { left: 0, top: 0, width: 870, height: 1600 }],
  ['865a8f15.jpg'], ['8211f5e0.jpg'], ['ab7f03a3.jpg'], ['8610d05e.jpg'], ['6e10baf4.jpg'],
];
(async () => {
  fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT, { recursive: true });
  let i = 0;
  for (const [f, crop] of ORDER) {
    i++; const nn = String(i).padStart(2, '0');
    let buf = await sharp(path.join(SRC, f)).rotate().toBuffer();
    if (crop) buf = await sharp(buf).extract(crop).toBuffer();
    await sharp(buf).resize({ width: 1400, height: 1400, fit: 'inside', withoutEnlargement: true })
      .jpeg({ quality: 80, mozjpeg: true, progressive: true }).toFile(path.join(OUT, `${nn}.jpg`));
    await sharp(buf).resize({ width: 260, height: 195, fit: 'cover', position: 'attention' })
      .jpeg({ quality: 70, mozjpeg: true }).toFile(path.join(OUT, `${nn}-t.jpg`));
  }
  // copertina card in evidenza (1600×900): la statua intera sulla destra, con i bordi sfumati nel blu del sito,
  // così il testo della card (a sinistra) non la copre e su telefono resta visibile il volto.
  const src = path.join(SRC, ORDER[0][0]);
  const bg = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900"><defs>
    <radialGradient id="g" cx="68%" cy="42%" r="75%"><stop offset="0" stop-color="#2b3366"/><stop offset="1" stop-color="#151b3c"/></radialGradient>
    </defs><rect width="1600" height="900" fill="url(#g)"/></svg>`);
  const fg = await sharp(src).rotate().resize({ height: 900 }).ensureAlpha().toBuffer({ resolveWithObject: true });
  const W = fg.info.width;
  const mask = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="900"><defs>
    <linearGradient id="h"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".22" stop-color="#fff"/>
    <stop offset=".86" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
    <rect width="${W}" height="900" fill="url(#h)"/></svg>`);
  const fgm = await sharp(fg.data).composite([{ input: mask, blend: 'dest-in' }]).png().toBuffer();
  await sharp(bg).composite([{ input: fgm, left: 760, top: 0 }])
    .jpeg({ quality: 80, mozjpeg: true, progressive: true }).toFile(path.join(__dirname, 'assets', 'img', 'evento-novena-immacolata-2026.jpg'));
  console.log('ok novena-immacolata-2026:', i, 'foto');
})().catch(e => { console.error(e); process.exit(1); });
