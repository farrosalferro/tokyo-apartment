# English-capable medical facilities near Meguro Station (notes)

Anchor: 品川区上大崎3-1-1 (Meguro Central Square), radius about 3 km. Data in `medical.csv` (30 rows). Fetched 2026-12-10.
Addresses are given as printed on the MHLW list or the clinic's own page (full-width digits changed to half-width; trailing furigana noise in the MHLW spreadsheet removed). The Tokyo "hospitals accepting foreign patients" pages print only Google Maps links, not addresses, so addresses come from the MHLW spreadsheet and clinic sites. No coordinates anywhere.

## How to see a doctor in Japan
- Bring your insurance. Since 2025-12-02 the old paper/plastic health insurance card can no longer be used; show the My Number card registered as a health insurance card (マイナ保険証) or the 資格確認書 (certificate of eligibility), which insurers issue free to people without a registered card (MHLW, https://www.mhlw.go.jp/stf/web_magazine/closeup/31.html). Without either, a clinic may charge the full 100% fee (Keishin Gotanda Eye Clinic's own site says this). Also carry your 在留カード. How a newly arrived resident gets the first card or certificate (municipal National Health Insurance vs employer insurance): INFERRED, ask the ward office or employer.
- Clinic first, hospital second. Walk-in clinics (診療所/クリニック) handle most illnesses and need no referral; many accept online or phone booking. Ask the clinic for a referral letter (紹介状) if you need a hospital specialist.
- Large-hospital initial fee (選定療養費). Designated large hospitals (特定機能病院 and general hospitals with 200+ beds designated as regional support or referral-priority hospitals) charge an extra "special fee" if you arrive without a referral letter. MHLW leaflet (https://www.mhlw.go.jp/content/12400000/000963828.pdf) sets the minimum at 7,000 yen (medical) and 5,000 yen (dental) for a first visit, 3,000 yen / 1,900 yen for a return visit, tax included, from 2022-10-01. Each hospital sets its own amount at or above the minimum, and the rules were revised again in 2025 (hospital notices seen in search only). Which of the hospitals in the CSV are subject: NOT VERIFIED. Confirm on each hospital's page. Ambulance arrivals and visits ending in admission are generally exempt (hospital notices, not an MHLW page).
- Call 119 for life-threatening emergencies (ambulance and fire; Tokyo Fire Department offers simultaneous interpretation in English, Chinese, Korean, Portuguese and Spanish, https://www.tfd.metro.tokyo.lg.jp/ts/sa/info_center.html). Call #7119 (or 03-3212-2323) when unsure whether to go to hospital or call an ambulance; it is open 24h, 365 days, but the page does not state foreign-language support, so expect Japanese. The English web version of the Tokyo emergency guide exists (https://www.tfd.metro.tokyo.lg.jp/ts/ems/page03.html).
- Himawari (03-5285-8181, daily 9:00-20:00, English/Chinese/Korean/Thai/Spanish) helps find a clinic that speaks your language and explains the system. Free; the caller pays the phone charge.

## Hotline check
| Line | Number | What the official page says | Page |
|---|---|---|---|
| Tokyo Himawari | 03-5285-8181 | "Everyday from 9 a.m. to 8 p.m. (365 days a year)"; English, Chinese, Korean, Thai, Spanish | https://www.hokeniryo.metro.tokyo.lg.jp/iryo/iryo_hoken/medical_info_eng/himawari |
| #7119 | #7119 / 03-3212-2323 | 24h, 365 days; doctors, nurses, former paramedics. Foreign-language support: NOT FOUND | https://www.tfd.metro.tokyo.lg.jp/lfe/kyuu_adv/soudan-center.html |
| AMDA International Medical Information Center | 0120-339-266 (03-6233-9266) | Number confirmed on AMDA's own site; the site shows "平日 10:00-16:00" for inquiries; phone consultation hours and languages not stated on the pages read | https://www.amdamedicalcenter.com/ |

## Sources used (fetched 2026-12-10)
- MHLW list of hospitals accepting foreign patients: https://www.mhlw.go.jp/stf/newpage_05774.html (published 2026-06-30, partly revised 2026-08-06 including Tokyo; xlsx https://www.mhlw.go.jp/content/10800000/001753496.xlsx, sheet 13 東京都). Main source of Japanese addresses and languages.
- Tokyo hospitals/clinics accepting foreign patients (Himawari-linked pages): https://www.hokeniryo.metro.tokyo.lg.jp/iryo/iryo_hoken/medical_info/hospitals_list (page itself says last updated 2023-01-01); ward pages `.../hospitals_list/shinagawaku` and `.../hospitals_list/meguroku`.
- Tokyo Himawari English page: https://www.hokeniryo.metro.tokyo.lg.jp/iryo/iryo_hoken/medical_info_eng/himawari
- Meguro City "Available Medical Clinics (available English)" PDF, file dated 2026-08-07: https://www.city.meguro.tokyo.jp/documents/8796/08.pdf (romanized addresses only).
- Tokyo Fire Department pages listed in the table above.
- AMDA: https://www.amdamedicalcenter.com/ and https://www.amdamedicalcenter.com/activities; https://en.amda.or.jp/content/content0044.html lists a different Tokyo number (+81-3-5285-8088) with no hours.
- Australian Embassy page https://japan.embassy.gov.au/tkyo/medical.html: no facility list, only service pointers.
- JNTO guide https://www.jnto.go.jp/emergency/eng/mi_guide.html (read for how the search works; the search tool itself was not queried).
- Clinic and hospital own sites (address and language checks): meguro-derm.jp, kimura-clinic-meguro.jp, cedarmedicaltokyo.com, naminamicl.jp, keishin-eye.com, ebisuclinicganka.com, and the others in the CSV `url` column.
- MHLW selective-fee leaflet and insurance-card page as cited above.

## Blocked or unreachable
- himawari.metro.tokyo.jp and search.jsm-db.info (JNTO search): DNS failure from this machine, not a bot check; the interactive searches were not used. The Tokyo ward pages and the MHLW spreadsheet cover the same registry.
- US Embassy Tokyo doctors list (jp.usembassy.gov/u-s-citizen-services/doctors/): HTTP 403, not retried. UK GOV.UK medical facilities URL tried: 404. So no row uses `embassy_list`.
- cedarmedicaltokyo.com and naminamicl.jp/en/ returned 403 to plain curl but were readable with the fetch tool; nothing was circumvented.
- Shinagawa City medical consultation page (city.shinagawa.tokyo.jp ... 20200525183117.html): 404. Only search snippets seen; not used for any claim.
- `amda-imic.com` and `tokyofire-df.metro.tokyo.lg.jp`: my wrong URL guesses (DNS failure); ignored.

## Doubts and limits
- No stand-alone English-speaking ENT clinic within about 3 km was found in any official list. ENT is available as a department at the Japanese Red Cross Medical Center, NHO Tokyo Medical Center and Tokyo Saiseikai Central Hospital (English listed on the MHLW list). Kumada Clinic (Nishi-Azabu) and Kijima (Tomigaya) are farther than 3 km and were left out.
- Cedar Medical Clinic Tokyo: its site prints the address only in English ("MT Building 2nd Floor, 2 Chome-1-9 Mita, Meguro City"). The Japanese address in the CSV (東京都目黒区三田2-1-9 MTビル2F) is from the project's earlier `pois_manual.csv` row sv07 and was not found printed in Japanese on the clinic site. Basis is own_site only (it is not in the MHLW list).
- Kimura Clinic: phone 03-3713-3635 on its own site and in the Meguro City list; `pois_manual.csv` has 03-3822-4112 (from a third-party listing). The clinic's own site does not mention English; the Meguro City list does.
- Several rows are about 2.5-3.2 km away and are borderline: NHO Tokyo Medical Center, Tokyo Saiseikai Central, Mochizuki Medical Clinic, Takanawa Naika (Minato), Yutenji Eishin Dental. Distances were judged from town names, not measured.
- English ability is as reported by each facility to the registry (MHLW/Tokyo), not tested. Directories warn information may be out of date: call first.
- MHLW "category 1" in the spreadsheet means the prefecture selected the hospital as able to treat foreign emergency inpatients; JMIP means certified under the Japan Medical Service Accreditation for International Patients.
- Name_ja for Nakano Dental is blank (the registry prints only the romanized name).
