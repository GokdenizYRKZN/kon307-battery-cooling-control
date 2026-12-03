# Parametre tablosu (fizibilite v2)

Durum: **OKUNDU** = değer kaynağın metninde görüldü; **ZAYIF** = kaynak metninde doğrulanamadı; **VARSAYIM** = ekip tasarım kararı.
Rapora girmeden önce her değer PDF'te ekipçe kontrol edilmeli.

| Sembol | Değer | Durum | Kaynak / not |
|---|---|---|---|
| Hücre kütlesi | 1,101 kg (78 Ah) | OKUNDU | [1], "Cell architecture" bölümü |
| Paket dizilimi | 96s2p, 192 hücre, 211,4 kg | VARSAYIM | Yalnız hücre kütlesi; kasa ve plaka hariç |
| cb | 1000 J/kgK | OKUNDU | [2] Tablo 4, "battery cell core (effective)". Başka hücre tipi; [3] Tablo 3'te LFP için 1033 |
| cc, yoğunluk | 3300 J/kgK, 1071 kg/m3 | OKUNDU | [3] Tablo 3, %50 su + %50 etilen glikol |
| UA | yaklaşık 283 W/K, sabit | OKUNDU + HESAP | [4] Tablo 3'ün 6 satırından bizim hesabımız (260-296 W/K) |
| dU/dT | 0,2 mV/K (%50 SOC) | OKUNDU | [5] arXiv sürümü; 26 Ah hücre. Hücre genelinde +-0,3 mV/K içinde, SOC'ye ve akım yönüne bağlı |
| Hücre direnci | 1,8 mohm | ZAYIF | Yalnızca arama sonucu özetinde görüldü (ID.3 hücresi, 1C, 10 s, 20 C). Asıl makale bulunup okunmalı |
| Tp, Ts | 2 s, 5 s | VARSAYIM | Pompa ve sensör zaman sabitleri |
| mc | 4 kg | VARSAYIM | Plakadaki soğutucu kütlesi |
| Debi sınırı | 1-20 L/min | VARSAYIM | [4] yalnızca 10 ve 20 L/min veriyor; altı dışdeğerleme |

## Dikkat edilecekler
- UA hesabı: `G = Qmax/(Tmax-Tin)`, `UA = 1/(1/G - 1/(2 mdot cc))`. Tmax ortalama sıcaklık değildir ve Tmax ile Qmax aynı anda olmayabilir. Mertebe tahminidir.
- [4] farklı bir paket (73,8 kWh, hızlı şarj). Parametreler birden fazla bataryadan derlendi; tek bir gerçek aracı temsil etmiyor.
- [2] Tablo 2: 403 V x 160 Ah = 64,5 kWh, oysa 77 kWh yazıyor. Bu satır kullanılmadı.
- [1] kendi içinde 268 ve 286 Wh/kg veriyor. Bu sayı kullanılmadı.

## Kaynaklar
[1] F. J. Günter and N. Wassiliadis, "State of the Art of Lithium-Ion Pouch Cells in Automotive Applications: Cell Teardown and Characterization," *J. Electrochem. Soc.*, vol. 169, no. 3, p. 030515, Mar. 2022, doi: 10.1149/1945-7111/ac4e11.
[2] E. S. Dagnaw, A. G. Aga, and G. Sufe, "Energy efficient thermal and hydraulic performance analysis of a serpentine liquid cooled lithium ion battery pack for electric vehicles," *Scientific Reports*, vol. 16, no. 1, Apr. 2026, doi: 10.1038/s41598-026-46404-1.
[3] H. Zhu, P. Shi, X. Dong, and B. Hai, "Numerical Analysis of Temperature Rise Characteristics of Parallel Serpentine Channel Lithium Battery Modules," *ACS Omega*, vol. 10, no. 29, pp. 31706-31721, Jul. 2025, doi: 10.1021/acsomega.5c02654.
[4] N. Dai and J. Long, "Research on fast-charging battery thermal management system based on refrigerant direct cooling," *Scientific Reports*, vol. 13, no. 1, Jul. 2023, doi: 10.1038/s41598-023-38330-3.
[5] Z. Geng, J. Groot, and T. Thiringer, "A Time- and Cost-Effective Method for Entropic Coefficient Determination of a Large Commercial Battery Cell," *IEEE Trans. Transportation Electrification*, vol. 6, no. 1, pp. 257-266, Mar. 2020, doi: 10.1109/tte.2020.2971454.
