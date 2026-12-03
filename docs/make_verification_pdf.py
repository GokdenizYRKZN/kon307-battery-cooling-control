# Builds docs/BTMS_teknik_dogrulama.pdf  (python docs/make_verification_pdf.py)
import os, io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image,
                                Table, TableStyle, PageBreak, KeepTogether)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FIG = os.path.join(ROOT, "figures")
OUT = os.path.join(ROOT, "docs", "BTMS_teknik_dogrulama.pdf")
F = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("DV", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", F + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVI", F + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("DVM", F + "DejaVuSansMono.ttf"))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")

INK = colors.HexColor("#1f2933"); MUTED = colors.HexColor("#5b6670"); ACC = colors.HexColor("#1f5fa8")
RULE = colors.HexColor("#d5dbe1"); TINT = colors.HexColor("#eef3f9"); WARN = colors.HexColor("#fff4e0")
st = {
    "title": ParagraphStyle("t", fontName="DVB", fontSize=20, leading=25, textColor=INK, spaceAfter=6),
    "sub": ParagraphStyle("s", fontName="DV", fontSize=10.5, leading=15, textColor=MUTED),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=14, leading=18, textColor=ACC, spaceBefore=6, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=11, leading=15, textColor=INK, spaceBefore=8, spaceAfter=3),
    "b": ParagraphStyle("b", fontName="DV", fontSize=9.4, leading=13.6, textColor=INK, spaceAfter=5),
    "cell": ParagraphStyle("c", fontName="DV", fontSize=8.4, leading=11, textColor=INK),
    "cellb": ParagraphStyle("cb", fontName="DVB", fontSize=8.4, leading=11, textColor=INK),
    "cap": ParagraphStyle("cap", fontName="DVI", fontSize=8.2, leading=11, textColor=MUTED, spaceAfter=8),
    "code": ParagraphStyle("code", fontName="DVM", fontSize=7.8, leading=10.4, textColor=INK),
    "bul": ParagraphStyle("bul", fontName="DV", fontSize=9.4, leading=13.6, textColor=INK, leftIndent=12, bulletIndent=2, spaceAfter=2),
}
W = A4[0] - 40 * mm

def P(t, s="b"): return Paragraph(t, st[s])
def bullets(items): return [Paragraph(t, st["bul"], bulletText="•") for t in items]

def eq(tex, size=12.5, note=None):
    fig = plt.figure(figsize=(0.01, 0.01)); fig.text(0, 0, f"${tex}$", fontsize=size, color="#1f2933")
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=220, bbox_inches="tight", pad_inches=0.04, transparent=True)
    plt.close(fig); buf.seek(0)
    img = Image(buf); img.drawWidth *= 72 / 220; img.drawHeight *= 72 / 220
    if img.drawWidth > W - 10:
        r = (W - 10) / img.drawWidth; img.drawWidth *= r; img.drawHeight *= r
    t = Table([[img, P(note, "cell") if note else ""]], colWidths=[W * 0.74, W * 0.26])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (0, 0), 14),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t

def fig(name, cap, width=W * 0.92):
    img = Image(os.path.join(FIG, name)); r = width / img.drawWidth
    img.drawWidth *= r; img.drawHeight *= r
    return KeepTogether([img, P(cap, "cap")])

def table(rows, widths, head=True, shade=None):
    data = [[Paragraph(str(c), st["cellb" if (head and i == 0) else "cell"]) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=[W * w for w in widths], repeatRows=1 if head else 0)
    s = [("GRID", (0, 0), (-1, -1), 0.4, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
         ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if head: s.append(("BACKGROUND", (0, 0), (-1, 0), TINT))
    for r in (shade or []): s.append(("BACKGROUND", (0, r), (-1, r), WARN))
    t.setStyle(TableStyle(s)); return t

def check(items, title="Kontrol listesi"):
    rows = [[Paragraph("<b>" + title + "</b>", st["cell"]), ""]] + [[Paragraph("☐", st["cell"]), Paragraph(i, st["cell"])] for i in items]
    t = Table(rows, colWidths=[W * 0.05, W * 0.95])
    t.setStyle(TableStyle([("SPAN", (0, 0), (-1, 0)), ("BACKGROUND", (0, 0), (-1, -1), TINT),
                           ("BOX", (0, 0), (-1, -1), 0.6, ACC), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return KeepTogether([Spacer(1, 4), t, Spacer(1, 8)])

def note(text):
    t = Table([[Paragraph(text, st["cell"])]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), WARN), ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#d9a441")),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return KeepTogether([t, Spacer(1, 8)])

def code(text):
    t = Table([[Paragraph(text.replace(" ", "&nbsp;").replace("\n", "<br/>"), st["code"])]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f4f5f7")), ("BOX", (0, 0), (-1, -1), 0.4, RULE)]))
    return KeepTogether([t, Spacer(1, 8)])

def block_diagram():
    f, ax = plt.subplots(figsize=(8.2, 3.0)); ax.set_xlim(0, 820); ax.set_ylim(0, 300); ax.axis("off")
    def box(x, y, w, h, t, main=False):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=8", fc="#e3edf8" if main else "white",
                                    ec="#1f5fa8" if main else "#8a949e", lw=1.6 if main else 1.1))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=9.5, weight="bold", color="#1f2933")
    def arr(x1, y1, x2, y2): ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#5b6670", lw=1))
    def line(xs, ys): ax.plot(xs, ys, color="#5b6670", lw=1)
    box(64, 136, 136, 48, "PI (ısı, W)"); box(232, 136, 136, 48, "Isı → debi", True); box(400, 136, 96, 48, "Pompa")
    box(528, 136, 170, 48, "Batarya + plaka"); box(200, 232, 200, 44, "İleri besleme Q_ff(I)"); box(350, 30, 170, 44, "Sensör + filtre")
    arr(14, 160, 64, 160); ax.text(14, 168, "30 °C", fontsize=8.5, color="#5b6670")
    arr(200, 160, 232, 160); arr(368, 160, 400, 160); arr(496, 160, 528, 160); arr(698, 160, 806, 160); ax.text(770, 168, "Tb", fontsize=8.5, color="#5b6670")
    arr(300, 232, 300, 184); line([14, 184], [254, 254]); arr(184, 254, 200, 254); ax.text(14, 262, "ölçülen akım I", fontsize=8.5, color="#5b6670")
    arr(613, 230, 613, 184); ax.text(613, 236, "bozucular: I, Tin", fontsize=8.5, color="#5b6670", ha="center")
    line([740, 740], [160, 52]); arr(740, 52, 520, 52); line([350, 132], [52, 52]); arr(132, 52, 132, 136); ax.text(140, 60, "filtreli Tf", fontsize=8.5, color="#5b6670")
    arr(300, 100, 300, 136); ax.text(300, 90, "ölçülen Tin, Tf", fontsize=8.5, color="#5b6670", ha="center")
    p = os.path.join(ROOT, "docs", "_block.png"); f.savefig(p, dpi=200, bbox_inches="tight"); plt.close(f); return p

def footer(c, d):
    c.saveState(); c.setFont("DV", 7.5); c.setFillColor(MUTED)
    c.drawString(20 * mm, 10 * mm, "KON 307E · Batarya sıvı soğutma kontrolü · Teknik doğrulama belgesi")
    c.drawRightString(A4[0] - 20 * mm, 10 * mm, f"Sayfa {d.page}"); c.restoreState()

S = []
# ---------------- cover / how to use
S += [P("Batarya Sıvı Soğutma Kontrolü", "title"),
      P("Teknik doğrulama belgesi · KON 307E dönem projesi · 2 Aralık 2026", "sub"), Spacer(1, 10),
      P("Bu belge, projede yapılan her işlemi adım adım anlatır ve ekibin bunları <b>bağımsız olarak kontrol etmesini</b> sağlar. "
        "Rapordaki her sayının nereden geldiği, hangi denklemle hesaplandığı ve hangi dosyada bulunduğu burada yazar."),
      P("<b>Nasıl kullanılır:</b> Her bölümün sonunda bir kontrol listesi var. Ekip üyeleri bölümleri paylaşıp hesapları elle veya "
        "MATLAB'da tekrar yapmalı, tutan maddeleri işaretlemelidir. Turuncu kutular bilinen zayıf noktaları ve dikkat edilmesi gerekenleri gösterir."),
      note("<b>Önemli:</b> Bu çalışma yapay zekâ desteğiyle (Claude, Anthropic, Opus 5.5) yapıldı. Ders yönergesi, rapordaki her şeyin "
           "öğrenciler tarafından doğrulanmasını ve atıf yapılan her kaynağın okunmasını istiyor; uydurma veya hatalı atıf raporu 0 puan yapar. "
           "Bu belge o doğrulamayı kolaylaştırmak için hazırlandı, doğrulamanın yerini tutmaz."),
      P("İçerik", "h2")]
S += bullets(["1. Projenin özeti ve dosya haritası", "2. Sistem, birimler ve işaret kuralları", "3. Model denklemleri ve türetilmeleri",
              "4. Parametreler ve kaynakları", "5. Çalışma noktası: elle hesap", "6. UA tahmini: elle hesap",
              "7. Doğrusallaştırma ve transfer fonksiyonu", "8. Temel kontrolcü (PI) ve kararlılık analizi",
              "9. Son kontrolcü (ısı + tersleme + ileri besleme)", "10. Simülasyon testleri ve beklenen sonuçlar",
              "11. Kodla doğrulama: hangi betik ne verir", "12. Bilinen sınırlar, açık noktalar ve son kontrol listesi"])
S.append(PageBreak())

# ---------------- 1
S += [P("1. Projenin özeti ve dosya haritası", "h1"),
      P("Bir elektrikli araç batarya paketi, soğuk plakadan geçen sıvının debisi ayarlanarak 30 °C'de tutuluyor. "
        "Fiziksel model Simscape'te kuruldu; iki kontrolcü karşılaştırıldı:"),
      *bullets(["<b>Temel kontrolcü:</b> debiyi doğrudan hesaplayan PI (<font name='DVM'>btms_model_pi.slx</font>).",
                "<b>Son kontrolcü:</b> çekilecek ısıyı (W) hesaplayan PI + akımdan ileri besleme + ısıyı debiye çeviren model tersleme (<font name='DVM'>btms_model.slx</font>)."]),
      P("Son kontrolcü nominalde, tek tek ve birlikte ±%10 parametre değişimlerinde ve denenen sensör hatalarında dört performans hedefinin hepsini tutuyor. "
        "Giriş suyu +5 °C ısındığında ise pompa doyuyor ve sıcaklık hedefin 2,5 °C üstüne çıkıyor."),
      P("Dosya haritası", "h2"),
      table([["Dosya", "Ne yapar"],
             ["model/btms_params.m", "Bütün parametreler, çalışma noktası, kontrolcü kazançları. Model açılınca otomatik çalışır."],
             ["model/btms_model.slx", "Son model: Simscape tesis + ısı tabanlı kontrolcü."],
             ["model/btms_model_pi.slx", "Karşılaştırma modeli: aynı tesis + debi tabanlı PI."],
             ["model/btms_validate.m", "Son modeli bağımsız RK4 çözümüyle karşılaştırır; ±%10, gürültü ve giriş suyu testleri."],
             ["model/btms_robustness.m", "Son kontrolcünün kararlılık payları (3 akım) ve 8 birleşik ±%10 durumu."],
             ["model/btms_analysis.m", "PI modeli için doğrusallaştırma, Bode, kök yer eğrisi, Nyquist, filtre karşılaştırması."],
             ["model/btms_report_figures.m", "Rapordaki karşılaştırma grafikleri ve sensör hatası testi."],
             ["feasibility/btms_controller_study.m", "Üç kontrolcü yapısı için 225 ayarlık tarama (RK4)."],
             ["feasibility/btms_feasibility_v2.m", "UA'nın tablodan hesabı ve ilk PI taraması."],
             ["feasibility/btms_feasibility.m", "İlk deneme; değerlerin hepsi varsayım, artık kullanılmıyor."],
             ["parameters.md", "Parametre tablosu ve kaynak durumu."],
             ["figures/", "Bütün grafikler (PNG)."]], [0.36, 0.64]),
      Spacer(1, 6),
      check(["Bütün dosyalar klasörde var ve MATLAB R2026b'de açılıyor.",
             "<font name='DVM'>model</font> klasörüne geçip <font name='DVM'>btms_model</font> açılınca parametreler kendiliğinden yükleniyor (PreLoadFcn)."]),
      PageBreak()]

# ---------------- 2
S += [P("2. Sistem, birimler ve işaret kuralları", "h1"),
      P("Hesapları kontrol ederken en sık hata kaynağı birimler ve işaretlerdir. Projedeki kurallar şunlar:"),
      table([["Büyüklük", "Sembol", "Birim", "Not"],
             ["Batarya sıcaklığı", "Tb", "°C (Simscape içinde K)", "Isı üretimi denkleminde T kelvin olmalı: 30 °C = 303,15 K."],
             ["Soğutucu ortalama sıcaklığı", "Tc", "°C", "Plakadaki giriş ve çıkışın ortalaması kabul edildi."],
             ["Giriş suyu sıcaklığı", "Tin", "°C", "Nominal 20 °C."],
             ["Soğutucu kütle debisi", "ṁ", "kg/s", "L/min → kg/s: × 1,071/60. 1 L/min = 0,01785 kg/s; 20 L/min = 0,357 kg/s."],
             ["Batarya akımı", "I", "A", "Deşarjda pozitif; ısı üretimi I<super>2</super> ile artar."],
             ["Isı akışları", "Q", "W", "Pozitif = bataryada üretilen veya soğutucunun çektiği ısı."],
             ["Hata", "e", "K", "e = Tf − Tref. Sıcaklık yüksekse e &gt; 0 ve kontrolcü daha çok soğutur."]], [0.24, 0.1, 0.2, 0.46]),
      Spacer(1, 6),
      P("<b>İşaret kuralı:</b> Debi artınca batarya soğur, yani tesisin kazancı negatiftir. Kontrol tasarımında bu yüzden −G(s) kullanıldı; "
        "−G(s) pozitif kazançlı bir sistemdir ve klasik tasarım kuralları doğrudan uygulanır. Kontrolcü de hatayı e = Tf − Tref olarak "
        "aldığı için (genelde tersi alınır) iki eksi birbirini götürür ve çevrim negatif geri beslemeli olur."),
      P("<b>Ondalık ayırıcı:</b> Metinde virgül (1446,05), denklem görsellerinde ve MATLAB çıktılarında nokta (1446.05) kullanıldı; ikisi aynı sayıdır."),
      check(["Isı üretimi denkleminde sıcaklığın kelvin, diğer her yerde °C kullanıldığı doğru.",
             "L/min → kg/s dönüşümü (1,071 kg/L) kontrol edildi.",
             "e = Tf − Tref tanımı ile −G(s) birlikte negatif geri besleme veriyor."]),
      PageBreak()]

# ---------------- 3
S += [P("3. Model denklemleri ve türetilmeleri", "h1"),
      P("Model iki toplu (lumped) enerji dengesinden oluşur: biri batarya, biri plakadaki soğutucu için. Pompa ve sensör birinci dereceden gecikme olarak eklenir."),
      P("3.1 Isı üretimi", "h2"),
      eq(r"Q_{gen} = R\,I^{2} + I\,T_b\,N_s\,\frac{dU}{dT}", note="Joule + entropik ısı. T<sub>b</sub> kelvin. Kaynak: Nam &amp; Ahn 2025, Misznéder vd. 2026."),
      P("Birinci terim direnç kaybıdır. İkinci terim tersinir (entropik) ısıdır; N<sub>s</sub> seri hücre sayısıdır, çünkü dU/dT tek hücre içindir. "
        "Bu terimin işareti dU/dT'nin işaretine ve akım yönüne bağlıdır; projede 0,2 mV/K pozitif alındı, yani deşarjda ısı ekler."),
      P("3.2 Batarya enerji dengesi", "h2"),
      eq(r"m_b c_b \frac{dT_b}{dt} = Q_{gen} - UA\,(T_b - T_c)", note="Isıl kütle × sıcaklık değişimi = giren − çıkan ısı."),
      P("3.3 Soğutucu enerji dengesi (bizim basitleştirmemiz)", "h2"),
      eq(r"m_c c_c \frac{dT_c}{dt} = UA\,(T_b - T_c) - 2\,\dot m\,c_c\,(T_c - T_{in})"),
      P("<b>2 çarpanı nereden geliyor?</b> Soğutucunun taşıdığı ısı ṁ c<sub>c</sub> (T<sub>out</sub> − T<sub>in</sub>)'dir. "
        "T<sub>c</sub> = (T<sub>in</sub> + T<sub>out</sub>)/2 kabulüyle T<sub>out</sub> = 2T<sub>c</sub> − T<sub>in</sub> olur ve "
        "T<sub>out</sub> − T<sub>in</sub> = 2(T<sub>c</sub> − T<sub>in</sub>) bulunur. Bu kabul çok düşük debide (soğutucu neredeyse "
        "bataryanın sıcaklığına ulaştığında) T<sub>out</sub>'u gerçekçi olmayan şekilde yüksek verebilir."),
      P("3.4 Kararlı durumda seri iletkenlik", "h2"),
      P("Türevler sıfırken iki denklemden Q = UA(T<sub>b</sub> − T<sub>c</sub>) = 2ṁc<sub>c</sub>(T<sub>c</sub> − T<sub>in</sub>) elde edilir. "
        "T<sub>c</sub> yok edilince iki ısıl direnç seri bağlanmış gibi davranır:"),
      eq(r"Q = G_{eff}(\dot m)\,(T_b - T_{in}), \qquad G_{eff}(\dot m)=\left(\frac{1}{UA}+\frac{1}{2\,\dot m\,c_c}\right)^{-1}"),
      P("Bu formül projede üç yerde kullanılıyor: çalışma noktasının bulunması (Bölüm 5), UA'nın tablodan çıkarılması (Bölüm 6) ve son kontrolcünün tersleme adımı (Bölüm 9)."),
      P("3.5 Pompa, sensör ve filtre", "h2"),
      eq(r"\tau_p\,\dot{\dot m} = \dot m_{cmd}-\dot m,\quad \tau_s\,\dot T_m = T_b - T_m,\quad \tau_f\,\dot T_f = T_m + n - T_f",
         note="τ<sub>p</sub> = 2 s, τ<sub>s</sub> = 5 s, τ<sub>f</sub> = 10 s; n = ölçüm gürültüsü."),
      check(["Isı üretimindeki N<sub>s</sub> çarpanı ve kelvin kullanımı doğru.",
             "2 çarpanının türetilmesi (T<sub>c</sub> ortalama kabulü) anlaşıldı ve rapora yazıldı.",
             "Seri iletkenlik formülü iki dengeden türetilerek tekrar elde edildi.",
             "Simscape modelinde Thermal Resistance = 1/UA, Thermal Mass değerleri m<sub>b</sub>, c<sub>b</sub> ve m<sub>c</sub>, c<sub>c</sub> (model içinde açıp bakın)."]),
      PageBreak()]

# ---------------- 4
S += [P("4. Parametreler ve kaynakları", "h1"),
      P("Değerler farklı bataryalardan derlendi; model tek bir gerçek aracı temsil etmez. Sarı satırlar doğrulanmamış veya bizim varsayımımız olan değerlerdir."),
      table([["Parametre", "Değer", "Hesap / kaynak", "Durum"],
             ["Hücre kütlesi", "1,101 kg", "Günter &amp; Wassiliadis 2022 (VW ID.3, 78 Ah)", "Kaynakta okundu"],
             ["Paket dizilimi", "96s2p = 192 hücre", "Bizim seçimimiz", "Varsayım"],
             ["Batarya kütlesi m<sub>b</sub>", "211,392 kg", "192 × 1,101", "Hesap"],
             ["Özgül ısı c<sub>b</sub>", "1000 J/(kg K)", "Dagnaw vd. 2026, Tablo 4 (başka hücre)", "Kaynakta okundu"],
             ["Hücre direnci", "1,8 mΩ", "Yalnızca bir arama özetinde görüldü", "DOĞRULANMADI"],
             ["Paket direnci R", "0,0864 Ω", "96/2 × 1,8 mΩ (96 seri, 2 paralel)", "Hesap"],
             ["Entropi katsayısı dU/dT", "0,2 mV/K", "Geng vd. 2020, %50 SOC, 26 Ah hücre (arXiv sürümü okundu)", "Kaynakta okundu"],
             ["Soğutucu c<sub>c</sub>, yoğunluk", "3300 J/(kg K), 1071 kg/m³", "Zhu vd. 2025, Tablo 3 (%50 glikol)", "Kaynakta okundu"],
             ["UA", "282,8 W/K", "Dai &amp; Long 2023 Tablo 3'ten bizim hesabımız (Bölüm 6)", "Hesap"],
             ["Soğutucu kütlesi m<sub>c</sub>", "4 kg", "Bizim seçimimiz", "Varsayım"],
             ["τ<sub>p</sub>, τ<sub>s</sub>", "2 s, 5 s", "Bizim seçimimiz", "Varsayım"],
             ["Debi sınırları", "1–20 L/min", "Bizim seçimimiz; tablo yalnız 10 ve 20 L/min veriyor", "Varsayım"],
             ["OCV (açık devre gerilimi)", "96 × 3,7 V", "Isıyı etkilemez; elektrik devresi için", "Varsayım"]],
            [0.24, 0.2, 0.4, 0.16], shade=[2, 5, 10, 11, 12, 13]),
      Spacer(1, 6),
      note("<b>En kritik açık nokta hücre direnci.</b> Isının %60'ı (864 W / 1446 W) dirençten geliyor. Direnç değişirse çalışma noktası, "
           "kazançlar ve bütün sayılar değişir. Kaynağı bulunup PDF'i okunmadan bu değer rapora kaynaklı gibi yazılmamalı."),
      check(["Her \"Kaynakta okundu\" satırı için PDF indirildi, ilgili tablo veya sayfa bulundu ve değer aynı.",
             "Hücre direnci için kaynak bulundu (yoksa raporda varsayım olarak yazıldı).",
             "m<sub>b</sub> = 211,392 kg ve R = 0,0864 Ω elle hesaplandı.",
             "btms_params.m içindeki değerler bu tabloyla aynı."]),
      PageBreak()]

# ---------------- 5
S += [P("5. Çalışma noktası: elle hesap", "h1"),
      P("Çalışma noktası I = 100 A, T<sub>b</sub> = 30 °C, T<sub>in</sub> = 20 °C. Aşağıdaki adımlar hesap makinesiyle tekrarlanabilir."),
      P("Adım 1 — Isı üretimi", "h2"),
      eq(r"Q_J = R I^2 = 0.0864 \times 100^2 = 864.00\ \mathrm{W}"),
      eq(r"Q_E = I\,T\,N_s\,\frac{dU}{dT} = 100 \times 303.15 \times 96 \times 2\times10^{-4} = 582.05\ \mathrm{W}"),
      eq(r"Q_0 = 864.00 + 582.05 = 1446.05\ \mathrm{W}"),
      P("Adım 2 — Gereken debi", "h2"),
      P("Seri iletkenlik formülü ṁ için kapalı biçimde çözülür:"),
      eq(r"\dot m_0 = \frac{1}{2 c_c\left(\frac{T_b-T_{in}}{Q_0}-\frac{1}{UA}\right)} = \frac{1}{6600\,(6.9154\times10^{-3}-3.5361\times10^{-3})} = 0.044836\ \mathrm{kg/s}"),
      P("Bu yaklaşık 2,51 L/min eder; pompanın alt sınırı olan 1 L/min'in üstünde kalıyor."),
      P("Adım 3 — Soğutucu sıcaklığı ve enerji kontrolü", "h2"),
      eq(r"T_{c0} = T_b - \frac{Q_0}{UA} = 30 - \frac{1446.05}{282.8} = 24.887\ ^{\circ}\mathrm{C}"),
      eq(r"2\,\dot m_0\,c_c\,(T_{c0}-T_{in}) = 2\times0.044836\times3300\times4.887 = 1446.05\ \mathrm{W}\ \checkmark"),
      P("Adım 4 — Soğutma kapasitesi", "h2"),
      eq(r"G_{eff}(0.357) = \left(\frac{1}{282.8}+\frac{1}{2\times0.357\times3300}\right)^{-1} = 252.50\ \mathrm{W/K} \Rightarrow Q_{max}=2525\ \mathrm{W}"),
      P("200 A'de gereken ısı 0,0864 × 200<super>2</super> + 200 × 303,15 × 96 × 2×10<super>−4</super> = 4620 W'tır; bu tek plakanın kapasitesinin çok üstünde. "
        "Bu yüzden çalışma noktası 100 A seçildi. 120 A'de ısı 1942,6 W'tır (akım basamağı testi)."),
      note("<b>Düzeltildi:</b> Raporda önce 2526 W yazıyordu; fizibilite betiği UA'yı yuvarlamadan (282,92) kullandığı için. "
           "Rapor, modeldeki UA = 282,8 ile tutarlı olarak 2525 W'a düzeltildi. Fizibilite betiği hâlâ 2526 W yazdırır."),
      check(["Q<sub>J</sub> = 864,00 W, Q<sub>E</sub> = 582,05 W, Q<sub>0</sub> = 1446,05 W elle bulundu.",
             "ṁ<sub>0</sub> = 0,044836 kg/s elle bulundu.",
             "T<sub>c0</sub> = 24,887 °C ve enerji dengesi kontrolü tuttu.",
             "Kapasite 2525 W bulundu ve raporda 2525 W yazıyor.",
             "Simülasyonda 4000 s'den hemen önce Q<sub>gen</sub> ≈ 1446 W (btms_validate \"Energy check\" satırı)."]),
      PageBreak()]

# ---------------- 6
S += [P("6. UA tahmini: elle hesap", "h1"),
      P("Dai &amp; Long (2023), Tablo 3, altı benzetim durumu için giriş sıcaklığı, debi, en yüksek batarya sıcaklığı (T<sub>max</sub>) ve plakanın en yüksek ısı alışını (Q<sub>max</sub>) veriyor. "
        "Her satır için önce G = Q<sub>max</sub>/(T<sub>max</sub> − T<sub>in</sub>), sonra seri iletkenlik formülünden UA hesaplandı:"),
      eq(r"UA = \left(\frac{1}{G}-\frac{1}{2\,\dot m\,c_c}\right)^{-1}"),
      table([["T<sub>in</sub> (°C)", "Debi (L/min)", "ṁ (kg/s)", "T<sub>max</sub> (°C)", "Q<sub>max</sub> (kW)", "G (W/K)", "UA (W/K)"],
             ["10", "10", "0,1785", "55,0", "10,6", "235,56", "294,4"], ["15", "10", "0,1785", "56,0", "9,7", "236,59", "296,0"],
             ["20", "10", "0,1785", "56,8", "8,3", "225,54", "278,9"], ["10", "20", "0,3570", "54,2", "11,3", "255,66", "286,8"],
             ["15", "20", "0,3570", "56,0", "9,6", "234,15", "260,0"], ["20", "20", "0,3570", "56,6", "9,2", "251,37", "281,4"]],
            [0.13, 0.13, 0.13, 0.15, 0.15, 0.15, 0.16]),
      Spacer(1, 6),
      P("Ortalama 282,92 W/K; modelde 282,8 W/K kullanıldı (fark %0,04, sonuçları etkilemez). 10 ve 20 L/min ortalamaları 290 ve 276 W/K: "
        "debi iki katına çıkınca UA artmıyor, hatta biraz azalıyor. Bu yüzden UA modelde sabit alındı ve debinin etkisi yalnızca soğutucunun taşıdığı ısı üzerinden geliyor."),
      note("<b>Bu bir mertebe tahminidir.</b> (1) T<sub>max</sub> ortalama sıcaklık değil, en sıcak nokta; bu UA'yı olduğundan küçük gösterir. "
           "(2) T<sub>max</sub> ve Q<sub>max</sub> aynı anda oluşmamış olabilir. (3) Tablo 10 L/min altını kapsamıyor; çalışma noktası 2,5 L/min olduğundan "
           "modelin bu bölgesi dışdeğerleme. (4) Makale doğrudan soğutmalı farklı bir paket (73,8 kWh). Raporda bunların hepsi yazıyor; doğru yazıldığını kontrol edin."),
      check(["Dai &amp; Long Tablo 3'teki altı satır PDF'ten okundu ve yukarıdakiyle aynı.",
             "En az iki satırın UA'sı elle hesaplandı.",
             "Ortalama ~283 W/K bulundu."]),
      PageBreak()]

# ---------------- 7
S += [P("7. Doğrusallaştırma ve transfer fonksiyonu", "h1"),
      P("Durumlar x = [T<sub>b</sub>, T<sub>c</sub>, ṁ, T<sub>m</sub>], giriş ṁ<sub>cmd</sub>, çıkış T<sub>m</sub> (ölçülen sıcaklık, filtresiz). "
        "Denklemlerin çalışma noktasındaki kısmi türevleri A matrisini verir:"),
      table([["Eleman", "Formül", "Değer"],
             ["a<sub>11</sub> = ∂Ṫ<sub>b</sub>/∂T<sub>b</sub>", "(I N<sub>s</sub> dU/dT − UA)/(m<sub>b</sub> c<sub>b</sub>)", "−1,3287×10<super>−3</super>"],
             ["a<sub>12</sub> = ∂Ṫ<sub>b</sub>/∂T<sub>c</sub>", "UA/(m<sub>b</sub> c<sub>b</sub>)", "1,3378×10<super>−3</super>"],
             ["a<sub>21</sub> = ∂Ṫ<sub>c</sub>/∂T<sub>b</sub>", "UA/(m<sub>c</sub> c<sub>c</sub>)", "2,1424×10<super>−2</super>"],
             ["a<sub>22</sub> = ∂Ṫ<sub>c</sub>/∂T<sub>c</sub>", "−(UA + 2ṁ<sub>0</sub> c<sub>c</sub>)/(m<sub>c</sub> c<sub>c</sub>)", "−4,3842×10<super>−2</super>"],
             ["a<sub>23</sub> = ∂Ṫ<sub>c</sub>/∂ṁ", "−2 c<sub>c</sub> (T<sub>c0</sub> − T<sub>in</sub>)/(m<sub>c</sub> c<sub>c</sub>)", "−2,4433"],
             ["a<sub>33</sub>, b<sub>3</sub>", "−1/τ<sub>p</sub>, 1/τ<sub>p</sub>", "−0,5; 0,5"],
             ["a<sub>41</sub>, a<sub>44</sub>", "1/τ<sub>s</sub>, −1/τ<sub>s</sub>", "0,2; −0,2"]], [0.26, 0.5, 0.24]),
      Spacer(1, 4),
      P("<b>Dikkat:</b> a<sub>11</sub>'deki I N<sub>s</sub> dU/dT terimi entropik ısının sıcaklığa bağlı olmasından gelir (T kelvin olduğu için türevi 1). "
        "a<sub>23</sub> negatiftir: debi artınca soğutucu soğur. Bu, tesis kazancının negatif çıkmasının nedenidir."),
      P("Sonuç:"),
      eq(r"G(s)=\frac{T_m(s)}{\dot m_{cmd}(s)}=\frac{-3.2687\times10^{-4}}{(s+0.5)(s+0.2)(s+0.044506)(s+0.00066491)}"),
      P("Kutuplar: pompa (−0,5), sensör (−0,2) ve batarya–soğutucu ikilisinin 2×2 alt matrisinin özdeğerleri (−0,044506 ve −0,00066491). "
        "Bu 2×2 matrisin izi −4,5171×10<super>−2</super>, determinantı 2,9592×10<super>−5</super>; kökleri elle bulunabilir."),
      P("DC kazanç, türevler sıfırlanarak elde edilir (pompa ve sensörün DC kazancı 1):"),
      eq(r"G(0)=\frac{a_{12}\,a_{23}}{a_{11}a_{22}-a_{12}a_{21}}=\frac{1.3378\times10^{-3}\times(-2.4433)}{2.9592\times10^{-5}}=-110.46\ \mathrm{K\,s/kg}"),
      P("Kazanç kontrolü: −3,2687×10<super>−4</super> / (0,5 × 0,2 × 0,044506 × 0,00066491) = −110,46 ✓. "
        "Baskın zaman sabiti 1/0,00066491 = 1504 s."),
      fig("openloop_step.png", "Şekil 1. Açık çevrim: debi +0,01 kg/s artınca ölçülen sıcaklık yaklaşık 1,1 K (= 0,01 × 110,46) düşer. Grafiğin son değerini bu sayıyla karşılaştırın.", W * 0.56),
      P("Simscape modeli MATLAB'ın <font name='DVM'>linearize</font> komutuyla doğrusallaştırıldığında aynı G(s) bulunuyor (bağıl fark 2×10<super>−12</super>). "
        "Bu, modelin denklemleri doğru uyguladığını gösterir; fiziğin doğru olduğunu değil."),
      check(["A matrisinin elemanlarından en az üçü elle hesaplandı.",
             "2×2 alt matrisin özdeğerleri elle bulundu (−0,0445 ve −0,000665).",
             "DC kazanç −110,46 iki yoldan da tuttu.",
             "btms_analysis.m çıktısındaki \"Model vs analytic\" farkı ~1e−12."]),
      PageBreak()]

# ---------------- 8
S += [P("8. Temel kontrolcü (PI) ve kararlılık analizi", "h1"),
      P("Temel kontrolcü debiyi doğrudan hesaplar ve pozitif tesis −G(s) üzerine kurulur:"),
      eq(r"C(s)=K_p+\frac{K_i}{s},\qquad K_p=0.1368,\ K_i=2.941\times10^{-4}\qquad L(s)=C(s)\,[-G(s)]"),
      P("<b>Tasarım adımları:</b> (1) <font name='DVM'>pidtune</font> 65° faz payıyla başlangıç verdi. (2) Kesim frekansı, faz payı ve anti-windup süresi "
        "üzerinde 72 ayarlık tarama doğrusal olmayan modelde yapıldı; 8'i nominal hedefleri tuttu. (3) w<sub>c</sub> = 0,01 rad/s, 65° faz payı, anti-windup 50 s seçildi. "
        "Çıkış pompa aralığıyla sınırlı; doyumda integratör back-calculation ile düzeltiliyor:"),
      eq(r"\dot x_i = K_i e + K_b\,(u_{sat}-u),\qquad K_b=1/50\ \mathrm{s^{-1}}"),
      P("8.1 Bode diyagramı", "h2"),
      fig("bode_loop.png", "Şekil 2. Filtresiz çevrim L(s): kazanç payı 24,1 dB (0,0757 rad/s), faz payı 65,0° (0,00999 rad/s). |L(jw<sub>c</sub>)| = 1,0000 kontrol edildi.", W * 0.78),
      P("<b>Nasıl okunur:</b> Genlik 0 dB'yi kestiği frekansta (kesim frekansı) faz −115° civarında; −180°'ye 65° pay var. "
        "Faz −180°'yi kestiğinde genlik −24,1 dB; yani kazanç 10<super>24,1/20</super> = 16,1 kat artarsa çevrim kararsız olur."),
      P("8.2 Kök yer eğrisi", "h2"),
      fig("rlocus_zoom.png", "Şekil 3. Orijin yakını. Kareler tasarım kazancındaki kapalı çevrim kutupları: −0,0230, −0,0156, −0,0026 (ayrıca −0,205 ve −0,499 dışarıda). Hepsi gerçel ve sol yarı düzlemde.", W * 0.72),
      P("8.3 Nyquist", "h2"),
      fig("nyquist.png", "Şekil 4. Açık çevrimin sağ yarı düzlemde kutbu yok (P = 0) ve eğri −1'i çevrelemiyor (N = 0), dolayısıyla Z = N + P = 0: kapalı çevrim kararlı.", W * 0.62),
      P("8.4 Ölçüm filtresi", "h2"),
      P("10 s'lik birinci dereceden filtre kesim frekansında yaklaşık arctan(0,01 × 10) = 5,7° faz kaybettirir; ölçülen fark 65,0° → 59,4° (5,6°). "
        "Kazanç payı 24,1 → 17,3 dB. Bode, kök yer ve Nyquist grafikleri <b>filtresiz</b> çevrime aittir; bu raporda belirtilmeli."),
      check(["Bode'dan kazanç ve faz payı okunup betik çıktısıyla karşılaştırıldı.",
             "Kapalı çevrim kutupları (pole(feedback(L,1))) betikteki değerlerle aynı.",
             "Nyquist yorumu (P = 0, N = 0) doğru.",
             "Filtrenin faz kaybı 5,7° tahminiyle uyumlu."]),
      PageBreak()]

# ---------------- 9
bd = block_diagram()
S += [P("9. Son kontrolcü: ısı + tersleme + ileri besleme", "h1"),
      P("Bölüm 7'deki tesis kazancı akımla büyük ölçüde değişiyor: 60 A'de −598, 130 A'de −14 K s/kg (yaklaşık 42 kat). Sabit kazançlı PI bu yüzden yüksek akımda yavaşlıyor. "
        "Son kontrolcü debi yerine <b>çekilmesi gereken ısıyı</b> hesaplar ve fizik modelini kullanarak onu debiye çevirir."),
      fig(os.path.relpath(bd, FIG), "Şekil 5. Son kontrolcünün yapısı. Mavi kutu MATLAB Function bloğu Heat_to_Flow'dur.", W * 0.95),
      P("9.1 İstenen ısı", "h2"),
      eq(r"Q_{req}=Q_{ff}+K_{pQ}\,e+x_i,\qquad Q_{ff}=R_n I^2+I\,T_{ref}N_s\frac{dU}{dT},\qquad K_{pQ}=1268\ \mathrm{W/K}"),
      P("İleri besleme Q<sub>ff</sub>, ölçülen akımdan beklenen ısıyı nominal parametrelerle hesaplar; sıcaklık değişmeden önce tepki verir. "
        "T<sub>ref</sub> burada kelvindir (303,15 K)."),
      P("9.2 Tersleme", "h2"),
      eq(r"G=\frac{Q_{req}}{\max(T_f-T_{in},1)},\qquad G\in[G_{eff}(\dot m_{min}),G_{eff}(\dot m_{max})],\qquad \dot m=\frac{1}{2c_c\left(\frac{1}{G}-\frac{1}{UA_n}\right)}"),
      P("Bu, Bölüm 3.4'teki seri iletkenlik formülünün ṁ için çözülmüş hâlidir. <b>Kontrol:</b> çalışma noktasında e = 0, x<sub>i</sub> = 0 ise "
        "Q<sub>req</sub> = 1446,05 W, G = 144,605 W/K ve ṁ = 0,044836 kg/s çıkmalı; bu Bölüm 5'teki ṁ<sub>0</sub> ile aynı."),
      P("9.3 Kazançların seçimi", "h2"),
      P("Tersleme sonrası kontrolcünün gördüğü tesis yaklaşık 1/(m<sub>b</sub> c<sub>b</sub> s) olur (watt → sıcaklık, bir integratör). "
        "İstenen kesim frekansı w<sub>c</sub> için K<sub>pQ</sub> ≈ m<sub>b</sub> c<sub>b</sub> w<sub>c</sub>:"),
      eq(r"K_{pQ}=211392\times0.006=1268.35,\qquad K_{iQ}=K_{pQ}/465=2.7276"),
      P("Değerler 75 ayarlık taramadan (5 kesim frekansı × 5 integral süresi × 3 anti-windup süresi) seçildi. Anti-windup:"),
      eq(r"\dot x_i=K_{iQ}\,e+\frac{G_{sat}(T_f-T_{in})-Q_{req}}{T_{tQ}},\qquad T_{tQ}=50\ \mathrm{s}"),
      P("9.4 Neden bu yapı seçildi?", "h2"),
      table([["Yapı", "±%10 hedeflerini tutan ayar", "Gürültüde debi std (kg/s)", "+2 °C giriş suyu, 2000 s sonra hata"],
             ["A: PI (yeniden ayarlı)", "14 / 75", "0,0038–0,0049 (en sakin 4 ayar)", "0,24–0,30 °C"],
             ["B: ısı + tersleme", "26 / 75", "0,0024", "≈ 0"],
             ["C: B + ileri besleme (seçilen)", "26 / 75", "0,0024", "≈ 0"]], [0.3, 0.22, 0.24, 0.24]),
      Spacer(1, 4),
      P("Tarama RK4 betiğiyle yapıldı (btms_controller_study.m); bu sayılar Simscape modelinden değil. Seçilen ayarın Simscape sonuçları Bölüm 10'da. "
        "<b>Dürüstlük notu:</b> Basit PI'ı yeniden ayarlamak da ±%10 hedeflerini tutuyor; C yapısı gürültü ve giriş suyu bozucusundaki üstünlüğü için seçildi."),
      fig("r_bode_new.png", "Şekil 6. Son kontrolcünün çevrimi üç akımda neredeyse aynı: kesim 0,0054–0,0056 rad/s, faz payı 60,7–66,7°, kazanç payı 22,9–25,4 dB (filtre dahil).", W * 0.72),
      check(["Tersleme formülü seri iletkenlikten türetildi.",
             "Çalışma noktasında tersleme ṁ<sub>0</sub>'ı veriyor (elle hesap).",
             "K<sub>pQ</sub> ≈ m<sub>b</sub> c<sub>b</sub> w<sub>c</sub> mantığı anlaşıldı.",
             "Heat_to_Flow MATLAB Function kodu bu denklemlerle satır satır karşılaştırıldı (modelde bloğa çift tıklayın)."]),
      PageBreak()]

# ---------------- 10
S += [P("10. Simülasyon testleri ve beklenen sonuçlar", "h1"),
      P("Senaryo: 35 °C'den başlangıç, 100 A; 4000 s'de 120 A'ye basamak; 8000 s boyunca. Metriklerin tanımı betiklerde şöyle:"),
      table([["Metrik", "Tanım (kodda)", "Hedef"],
             ["Oturma süresi", "4000 s'den önce |T<sub>b</sub> − 30| &gt; 0,5 °C olan <b>son</b> an", "≤ 900 s"],
             ["Alttan inme", "4000 s'den önce 30 − min(T<sub>b</sub>)", "≤ 1 °C"],
             ["Bozucu tepesi", "4000 s'den sonra max(T<sub>b</sub>) − 30", "≤ 1 °C"],
             ["Kalıcı hata", "Simülasyon sonunda |T<sub>b</sub> − 30|", "≤ 0,1 °C"]], [0.2, 0.62, 0.18]),
      Spacer(1, 4),
      note("Oturma süresi eşiğe duyarlı: alttan inme 0,5 °C'yi az farkla aşarsa süre birden yüzlerce saniye uzar. PI'ın iki ±%10 ihlali bu yüzden."),
      fig("r_nominal.png", "Şekil 7. Nominal yanıt. Grafiklerde \"plain PI\" temel, \"new controller\" son kontrolcüdür.", W * 0.74),
      P("Beklenen sonuçlar (btms_validate.m ve btms_robustness.m)", "h2"),
      table([["Durum", "Oturma (s)", "Alttan inme (°C)", "Bozucu tepesi (°C)"],
             ["Nominal", "649", "0,05", "0,03"], ["R ×0,9 / ×1,1", "625 / 675", "0,05 / 0,04", "0,03 / 0,04"],
             ["m<sub>b</sub> ×0,9 / ×1,1", "618 / 684", "0,01 / 0,09", "0,04 / 0,03"], ["UA ×0,9 / ×1,1", "728 / 602", "0,09 / 0,02", "0,05 / 0,03"],
             ["8 birleşik ±%10 durum", "en kötü 826", "en çok 0,14", "en çok 0,07"], ["Gürültü 0,2 °C", "646", "0,06", "0,03"],
             ["Akım sensörü ±%5, ±%10", "648–649", "0,05", "en çok 0,06"], ["Giriş suyu sensörü ±1, ±2 °C", "634–672", "en çok 0,13", "en çok 0,06"]],
            [0.36, 0.2, 0.22, 0.22]),
      Spacer(1, 4),
      P("Karşılaştırma için temel PI (filtreli): nominal 584 s / 0,44 °C / 0,24 °C; m<sub>b</sub> +%10'da 1150 s ve UA −%10'da 1330 s (hedef dışı)."),
      fig("r_uncertainty.png", "Şekil 8. ±%10 değişimler. Kesik çizgi 900 s hedefi, noktalı çizgiler ±0,5 °C bandı.", W * 0.74),
      fig("r_inlet.png", "Şekil 9. Giriş suyu basamağı (6000 s, 120 A). +5 °C'de iki kontrolcüde de pompa 0,357 kg/s'de doyuyor: hata ~2,5 °C. Bu kontrolcü değil plaka sınırı.", W * 0.74),
      fig("r_noise.png", "Şekil 10. 0,2 °C ölçüm gürültüsünde debi komutu (iki kontrolcü de 10 s filtreli). Std: PI 0,0038, son 0,0019 kg/s.", W * 0.74),
      fig("r_sensor_error.png", "Şekil 11. Akım ve giriş suyu sensörü sabit hatalarında son kontrolcü. Sensör kayması, gecikmesi ve arızası denenmedi.", W * 0.74),
      check(["btms_validate.m çalıştırıldı ve tablodaki değerler (±1 s, ±0,01 °C) tuttu.",
             "btms_robustness.m çalıştırıldı: \"Combined cases missing a target: 0 of 8\".",
             "Grafiklerin eksen birimleri ve lejantları rapordaki açıklamalarla uyumlu.",
             "+5 °C sonucunun bir fiziksel sınır olduğu raporda doğru anlatılıyor."]),
      PageBreak()]

# ---------------- 11
S += [P("11. Kodla doğrulama: hangi betik ne verir", "h1"),
      P("MATLAB R2026b'de, Simscape ve Simulink Control Design kurulu olmalı. Önce model klasörüne geçin:"),
      code("cd('.../kon307/model')\nbtms_validate        % RK4 karşılaştırması + testler\nbtms_robustness      % kararlılık payları + 8 birleşik durum\nbtms_analysis        % PI modeli analizi, figures/ altına grafik yazar\nbtms_report_figures  % karşılaştırma grafikleri + sensör hatası testi"),
      P("Beklenen ilk satırlar:"),
      code("Simscape vs RK4: max |dT| = 0.0008 C\nEnergy check before step: Qgen=1446.05 W vs 1446.05 W expected at measured Tb\nnominal        settle=  649 s  undershoot=0.05 C  dist.peak=+0.03 C ..."),
      code("I=100 A flow 0.045: GM 22.9 dB, PM 60.7 deg, crossover 0.0056 rad/s, stable=1\n...\nCombined cases missing a target: 0 of 8"),
      code("G(s) analytic: gain -0.00032687, poles [-0.5 -0.2 -0.044506 -0.00066491]\nModel vs analytic, max relative difference 1e-5..1 rad/s: 2.23e-12\nLoop: GM=24.1 dB at 0.0757 rad/s, PM=65.0 deg at 0.00999 rad/s"),
      P("<b>RK4 karşılaştırmasının anlamı:</b> btms_validate.m aynı denklemleri Simulink'ten bağımsız olarak elle yazılmış bir Runge-Kutta döngüsüyle çözer. "
        "0,0008 °C fark, Simscape bağlantılarının, işaretlerin ve birimlerin doğru olduğunu gösterir. İki taraf da aynı denklemleri kullandığı için "
        "<b>denklemlerin kendisinin</b> gerçeği temsil ettiğini göstermez; o yüzden Bölüm 3'ün ayrıca kontrol edilmesi gerekir."),
      P("<b>Simulink içinde bakılacaklar:</b> Battery_Cooling_Plant alt sisteminde Heat_Source'un ısıyı bataryaya, Coolant_Heat_Removal'ın soğutucudan referansa "
        "aktardığını; PI_Controller içinde I_Sensor_Gain = 1 ve Tin_Sensor_Bias = 0 olduğunu (nominal) kontrol edin."),
      fig("m_plant.png", "Şekil 12. Simscape tesis modeli. Mavi: elektrik ağı, turuncu: termal ağ.", W * 0.78),
      check(["Dört betik hatasız çalıştı ve çıktılar yukarıdakiyle aynı.",
             "Simulink modelinde blok parametreleri btms_params.m değişkenlerine bağlı (sabit sayı yazılmamış).",
             "Heat_Generation ve Coolant_Transport kodları Bölüm 3 denklemleriyle aynı."]),
      PageBreak()]

# ---------------- 12
S += [P("12. Bilinen sınırlar, açık noktalar ve son kontrol listesi", "h1"),
      P("Bilinen sınırlar (raporda yazılı olmalı)", "h2"),
      *bullets(["Kontrolcü ve tesis aynı denklemleri kullanıyor; modelde olmayan etkiler test edilmedi. 0,03 °C gibi değerler iyimser.",
                "Hücre direnci doğrulanmadı.",
                "UA başka bir paketten bizim tahminimiz; 10 L/min altı dışdeğerleme.",
                "Batarya tek sıcaklık: hücreler arası sıcaklık farkı yok.",
                "Direnç ve entropi katsayısı SOC ve sıcaklıktan bağımsız sabit.",
                "Deneysel doğrulama yok.",
                "60–70 A gibi düşük akımlarda gereken debi pompanın alt sınırının altında: 30 °C tutulamaz, batarya daha soğuk kalır."]),
      P("Bu belgeyi hazırlarken bulunan küçük tutarsızlıklar", "h2"),
      *bullets(["Raporda kapasite 2526 W yazıyordu; modeldeki UA ile tutarlı olarak 2525 W'a düzeltildi (2 Aralık 2026).",
                "Raporda UA ortalaması \"283 W/K\", modelde 282,8 W/K: tutarlı ama raporda modelde kullanılan değer de belirtilebilir.",
                "Bode, kök yer ve Nyquist grafikleri filtresiz PI çevrimine aittir; raporda belirtildiği kontrol edilmeli."]),
      P("Kaynak kontrolü", "h2"),
      table([["Kaynak", "Raporda ne için", "Okundu", "PDF pakette"],
             ["Nam &amp; Ahn 2025 (WEVJ 16:279)", "Isı üretimi, enerji dengesi denklemleri", "☐", "☐"],
             ["Misznéder vd. 2026 (WEVJ 17:238)", "Isı üretimi, enerji dengesi denklemleri", "☐", "☐"],
             ["Dai &amp; Long 2023 (Sci Rep 13)", "UA tahmini, Tablo 3", "☐", "☐"],
             ["Günter &amp; Wassiliadis 2022 (JES 169:030515)", "Hücre kütlesi", "☐", "☐"],
             ["Dagnaw vd. 2026 (Sci Rep 16)", "Batarya özgül ısısı, Tablo 4", "☐", "☐"],
             ["Zhu vd. 2025 (ACS Omega 10:31706)", "Soğutucu özellikleri, Tablo 3", "☐", "☐"],
             ["Geng vd. 2020 (IEEE TTE 6:257)", "Entropi katsayısı; dergi sürümüne bakılmalı", "☐", "☐"],
             ["Hücre direnci kaynağı", "Henüz bulunmadı", "☐", "☐"]], [0.38, 0.4, 0.11, 0.11]),
      Spacer(1, 10),
      P("Bölüm sorumluları", "h2"),
      table([["Bölüm", "Kontrol eden", "Tarih", "Sorun var mı?"],
             ["3–4 Model ve parametreler", "", "", ""], ["5–6 Çalışma noktası ve UA", "", "", ""],
             ["7–8 Doğrusallaştırma ve PI", "", "", ""], ["9 Son kontrolcü", "", "", ""],
             ["10–11 Testler ve kod", "", "", ""], ["Kaynaklar", "", "", ""]], [0.34, 0.28, 0.16, 0.22]),
      ]

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
                      title="BTMS teknik doğrulama belgesi", author="KON 307E proje ekibi")
doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")], onPage=footer)])
doc.build(S)
os.remove(bd)
print("written", OUT)
