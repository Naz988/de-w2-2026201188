# Qərarlar jurnalı (ID: 2026201188)

1. **N/A məbləği silmək (167 sətir), median ilə doldurmamaq.** Doldurma gəlirə uydurma rəqəm əlavə edərdi; sətirlərin payı 0,27% olduğu üçün itki kiçikdir.
2. **Mənfi məbləği silmək (323 sətir), mütləq qiymətə çevirməmək.** Mənfi işarənin qaytarma, yoxsa səhv olduğunu bilmirik; çevirmək gəliri şişirdərdi.
3. **Outlier-i silmək (126 sətir, amount > 1440.28), saxlamamaq.** Dəyərlər median-dan (32.89) təxminən 500 dəfə böyükdür, daxiletmə səhvi kimi görünür; saxlasaydım ən çox gəlirli ay/şəhər nəticəsi təhrif olardı.
4. **Müştərisi tapılmayan 833 sifarişi analitikadan çıxarmaq (inner join), amma silməmək.** Şəhəri bilinmir, ona görə şəhər×ay cədvəlinə düşə bilməz; ayrıca fayla saxladım ki, itkisi görünsün (1,38%).
5. **Dublikat müştərini `customer_id` üzrə silmək.** Qalsaydı merge sifarişləri təkrarlayardı və `validate="m:1"` xəta verirdi.
6. **Boş emaili doldurmamaq (108 sətir).** Email təhlildə iştirak etmir, uydurma ünvan zərər verər.
