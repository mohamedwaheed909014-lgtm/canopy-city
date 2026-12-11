// Areas of Greater Cairo we serve. Shared by the page (window.FASILTY_AREAS) and the server (require).
// lat/lng/zoom point the satellite view at each area (coordinates from OpenStreetMap).
// status: "open" = taking bookings, "soon" = not yet.
(function (root) {
  const REGIONS = [
    { id: "new",   name: { ar: "القاهرة الجديدة والمدن الجديدة", en: "New Cairo & new cities" } },
    { id: "east",  name: { ar: "شرق ووسط القاهرة", en: "East & central Cairo" } },
    { id: "south", name: { ar: "جنوب القاهرة", en: "South Cairo" } },
    { id: "giza",  name: { ar: "الجيزة و٦ أكتوبر", en: "Giza & 6th of October" } },
  ];
  const H = (region, id, ar, en, lat, lng, zoom = 15, status = "open") => ({ region, id, name: { ar, en }, lat, lng, zoom, status });
  const hoods = [
    H("new", "fifth", "التجمع الخامس", "Fifth Settlement", 30.0038, 31.4249),
    H("new", "first", "التجمع الأول", "First Settlement", 30.0636, 31.4472),
    H("new", "rehab", "الرحاب", "Al Rehab", 30.0646, 31.4947),
    H("new", "narges", "النرجس", "El Narges", 30.0254, 31.4599, 16),
    H("new", "yasmeen", "الياسمين", "El Yasmeen", 30.0499, 31.4571, 16),
    H("new", "katameya", "القطامية", "Katameya", 29.9894, 31.4085),
    H("new", "madinaty", "مدينتي", "Madinaty", 30.0917, 31.6381, 14),
    H("new", "shorouk", "الشروق", "El Shorouk", 30.1492, 31.6292, 14),
    H("new", "newhelio", "هليوبوليس الجديدة", "New Heliopolis", 30.1836, 31.6527, 14),
    H("new", "badr", "مدينة بدر", "Badr City", 30.1428, 31.7428, 14),
    H("new", "obour", "العبور", "Obour City", 30.1914, 31.4505, 14),
    H("new", "capital", "العاصمة الإدارية", "New Administrative Capital", 30.0238, 31.7549, 14),
    H("east", "heliopolis", "مصر الجديدة", "Heliopolis", 30.1006, 31.3329),
    H("east", "nasr", "مدينة نصر", "Nasr City", 30.0521, 31.3422),
    H("east", "ainshams", "عين شمس", "Ain Shams", 30.1305, 31.3167),
    H("east", "marg", "المرج", "El Marg", 30.1421, 31.3360),
    H("east", "salam", "السلام", "El Salam", 30.1696, 31.4106),
    H("east", "matareya", "المطرية", "El Matareya", 30.1215, 31.3044, 16),
    H("east", "zeitoun", "الزيتون", "El Zeitoun", 30.1052, 31.3100, 16),
    H("east", "kobba", "حدائق القبة", "Hadayek El Kobba", 30.0822, 31.2825, 16),
    H("east", "abbasiya", "العباسية", "Abbassia", 30.0728, 31.2841, 16),
    H("east", "shubra", "شبرا", "Shubra", 30.0975, 31.2445, 16),
    H("east", "downtown", "وسط البلد", "Downtown", 30.0476, 31.2385, 16),
    H("east", "zamalek", "الزمالك", "Zamalek", 30.0630, 31.2196, 16),
    H("east", "garden", "جاردن سيتي", "Garden City", 30.0348, 31.2315, 16),
    H("south", "maadi", "المعادي", "Maadi", 29.9603, 31.2631),
    H("south", "mokattam", "المقطم", "Mokattam", 29.9945, 31.3299),
    H("south", "oldcairo", "مصر القديمة", "Old Cairo", 30.0174, 31.2332, 16),
    H("south", "helwan", "حلوان", "Helwan", 29.8500, 31.3333, 14),
    H("south", "may15", "مدينة ١٥ مايو", "15th of May City", 29.8320, 31.3648, 14),
    H("giza", "dokki", "الدقي", "Dokki", 30.0389, 31.2126, 16),
    H("giza", "mohandessin", "المهندسين", "Mohandessin", 30.0584, 31.2020, 16),
    H("giza", "agouza", "العجوزة", "Agouza", 30.0549, 31.2127, 16),
    H("giza", "imbaba", "إمبابة", "Imbaba", 30.0760, 31.2076, 16),
    H("giza", "giza", "الجيزة", "Giza", 29.9871, 31.2118),
    H("giza", "haram", "الهرم", "Haram", 29.9920, 31.1555),
    H("giza", "faisal", "فيصل", "Faisal", 30.0173, 31.2040),
    H("giza", "hadayekahram", "حدائق الأهرام", "Hadayek El Ahram", 29.9813, 31.1059),
    H("giza", "october", "٦ أكتوبر", "6th of October", 29.9723, 30.9409, 13),
    H("giza", "zayed", "الشيخ زايد", "Sheikh Zayed", 30.0483, 30.9832, 13),
  ];
  const data = { REGIONS, hoods };
  if (typeof module !== "undefined" && module.exports) module.exports = data;
  else root.FASILTY_AREAS = data;
})(this);
