export const meta = {
  name: 'terim-birligi',
  description: 'Redaktörlerin işaretlediği parçalar arası tutarsızlıkları Türkçesiyle karşılaştırıp düzeltme listesi çıkarır, ikinci ajan denetler',
  phases: [{ title: 'Öneri', detail: 'grup başına bir ajan', model: 'opus' }, { title: 'Denetim', detail: 'bağımsız denetçi', model: 'opus' }],
}
const S = { type: 'object', required: ['duzeltmeler', 'not'], properties: {
  duzeltmeler: { type: 'array', items: { type: 'object', required: ['birim', 'eski', 'yeni', 'sebep'], properties: {
    birim: { type: 'string', description: 'birim kimliği, ör. 5250 ya da M447' },
    eski: { type: 'string', description: 'çeviride BİREBİR geçen, o birimde yalnız bir kez bulunan metin parçası (işaretler ⟦…⟧ dahil)' },
    yeni: { type: 'string', description: 'yerine geçecek metin' },
    sebep: { type: 'string', description: 'en çok bir kısa cümle' } } } },
  not: { type: 'string', description: 'en çok iki cümle' } } }
const K = '/home/user/endonezyaca/ceviri_calisma'
const ORTAK = `Risale-i Nur külliyatının Endonezyaca çevirisinde son birlik turu. Önce ${K}/KILAVUZ.md dosyasını baştan sona oku.
Parçalar: ${K}/parcalar/<ad>.tr.txt (aslı) ve <ad>.id.txt (çevirisi); "@@<kimlik>" satırı birim başlığıdır.
Araç: \`cd ${K}/araclar && python3 bir.py 5250 M447\` birimin parçasını, aslını ve çevirisini gösterir; \`python3 bir.py --ara 'regex'\` çevirilerde, \`python3 bir.py --aratr 'regex'\` aslında arar.
KURALLAR:
- HİÇBİR DOSYAYI DEĞİŞTİRME; git çalıştırma. Yalnız düzeltme listesi döndür; betik uygulayacak.
- Ölçü Türkçe asıldır. Hiçbir şey ekleme, açıklama koyma, mana çıkarma. Yalnız aslının çevirisi.
- "eski" o birimin çevirisinde birebir ve tek geçmeli; gerektiği kadar bağlam al. ⟦A…⟧ ve ⟦c…⟧ işaretleri ne eksilsin ne artsın.
- Gerçekten gerekli olanı değiştir; zaten doğru olana dokunma. Doğal, akıcı, profesyonel Endonezyaca.
- Geçici dosya gerekiyorsa yalnız kendi klasörünü kullan: /tmp/birlik_`
const adlar = args.adlar
const r = await pipeline(adlar,
  a => agent(`${ORTAK}${a}/\n\nGÖREV LİSTESİ: ${K}/birlik/${a}.txt dosyasını oku ve bütün maddelerini tek tek yap.`, { label: `öneri:${a}`, phase: 'Öneri', schema: S, model: 'opus', effort: 'xhigh' }),
  (o, a) => o && agent(`${ORTAK}${a}_d/\n\nSen bağımsız denetçisin. Görev listesi: ${K}/birlik/${a}.txt. Başka bir uzman aşağıdaki düzeltmeleri önerdi. Her birini aslıyla ve bütün birimle birlikte oku: mana, dil, terim, "eski"nin birebir ve tek geçişi, işaretler. Yanlış, gereksiz ya da ekleme yapan öneriyi çıkar, kusurluyu düzelt, listede atlanan maddeyi tamamla. SONUÇ olarak uygulanacak TAM ve son listeyi döndür (değiştirmediklerin dahil).\n\nÖNERİLER:\n${JSON.stringify(o.duzeltmeler)}\n\nNOT: ${o.not}`, { label: `denetim:${a}`, phase: 'Denetim', schema: S, model: 'opus', effort: 'xhigh' })
    .then(d => ({ ad: a, oneri: o.duzeltmeler.length, ...(d || { duzeltmeler: [], not: 'DENETİM YOK' }) })))
return r.map((x, i) => x || { ad: adlar[i], eksik: true })
