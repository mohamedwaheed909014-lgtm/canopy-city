/**
 * Fasilty survey: creates the Google Form AND its linked response spreadsheet in your Google Drive.
 * How to use (2 minutes):
 *  1. Go to https://script.google.com and click 'New project'.
 *  2. Delete everything in the editor and paste this whole file.
 *  3. Click Save, choose the function 'createFasiltySurvey' and click Run.
 *  4. Approve the permissions (it only creates a form and a sheet in your Drive).
 *  5. Open 'Execution log': it prints the link to share and the edit link.
 */
function createFasiltySurvey() {
  var form = FormApp.create("فسيلتي – استبيان زراعة الأشجار ورعايتها عند البيوت | Fasilty – Home Tree Planting & Care Survey");
  form.setDescription("استبيان قصير (٥ دقايق) لمشروع في الجامعة الألمانية بالقاهرة عن تجربة الناس مع زراعة الأشجار ورعايتها في القاهرة الكبرى. مفيش إجابات صح وغلط، يهمنا اللي حصل فعلًا.\nA short (5-minute) survey for a German University in Cairo project about people's real experience planting and caring for trees in Greater Cairo. There are no right or wrong answers; we care about what actually happened.");
  form.setCollectEmail(false);
  form.setLimitOneResponsePerUser(false);
  form.setProgressBar(true);
  form.setConfirmationMessage('شكرًا جدًا! 🌳 Thank you very much!');

  // Pages (sections)
  var q0 = form.addMultipleChoiceItem().setTitle("موافقة / Consent").setHelpText("الاستبيان ده لمشروع جامعي في الجامعة الألمانية بالقاهرة (CSEN1096). الإجابات مجهّلة وبتتخزن بأمان، وتقدر تطلب مسحها في أي وقت (قانون حماية البيانات الشخصية ١٥١ لسنة ٢٠٢٠). / This survey is for a German University in Cairo course project (CSEN1096). Answers are anonymised and stored securely; you can ask for deletion at any time (Personal Data Protection Law 151/2020).").setRequired(true);
  var q1 = form.addMultipleChoiceItem().setTitle("١. أي وصف ينطبق عليك أكتر؟ / 1. Which describes you best?").setRequired(true);
  var q2 = form.addListItem().setTitle("٢. في أي منطقة؟ / 2. Which area?").setRequired(true);
  var q3 = form.addMultipleChoiceItem().setTitle("٣. نوع السكن / 3. Type of home").setRequired(true);
  var q4 = form.addMultipleChoiceItem().setTitle("٤. بقالك قد إيه في السكن ده؟ / 4. How long have you lived there?").setRequired(false);
  var pHome = form.addPageBreakItem().setTitle("تجربتك مع الشجر في البيت / Your experience with trees at home");
  var q5 = form.addMultipleChoiceItem().setTitle("٥. في آخر سنتين، زرعت شجرة أو نبات كبير عند بيتك؟ / 5. In the last 2 years, did you plant a tree or large plant at your home?").setRequired(true);
  var q6 = form.addTextItem().setTitle("٦. كام شجرة تقريبًا؟ (رقم) / 6. Roughly how many trees? (number)").setRequired(false);
  q6.setHelpText("اكتب ٠ لو مفيش / Write 0 if none");
  var q7 = form.addMultipleChoiceItem().setTitle("٧. جبت الشتلة منين؟ / 7. Where did you get the sapling?").setRequired(false);
  var q8 = form.addMultipleChoiceItem().setTitle("٨. إيه اللي حصل لآخر شجرة زرعتها؟ / 8. What happened to the last tree you planted?").setRequired(true);
  var q9 = form.addCheckboxItem().setTitle("٩. مين بيرعى الجنينة أو الشجر دلوقتي؟ (اختار كل اللي ينطبق) / 9. Who looks after your garden or trees today? (all that apply)").setRequired(true);
  var q10 = form.addMultipleChoiceItem().setTitle("١٠. بتدفع كام في الشهر لحد يرعى الجنينة؟ / 10. How much do you pay per month for someone to look after your garden?").setRequired(true);
  var q11 = form.addMultipleChoiceItem().setTitle("١١. في آخر ٦ شهور، كام مرة الجنايني مجاش أو الشغل كان وحش؟ / 11. In the last 6 months, how many times did the gardener not show up or do poor work?").setRequired(false);
  var q12 = form.addTextItem().setTitle("١٢. بكام في الشهر هتحس إن الخدمة دي رخيصة لدرجة إنك تشك في جودتها؟ (جنيه) / 12. At what monthly price would this be so cheap you'd doubt its quality? (EGP)").setRequired(false);
  q12.setValidation(FormApp.createTextValidation().requireNumberBetween(0, 100000).setHelpText('اكتب رقم بالجنيه / Enter a number in EGP').build());
  q12.setHelpText("جنايني يزور بيتك مرتين في الشهر ويرعى لحد ٥ شجرات، ويبعتلك صورة بعد كل زيارة، ولو شجرة ماتت تتزرع غيرها ببلاش. / A gardener visits your home twice a month to care for up to 5 trees, sends you a photo after every visit, and replaces any tree that dies for free.");
  var q13 = form.addTextItem().setTitle("١٣. بكام في الشهر هتعتبرها لقطة (سعر كويس)؟ (جنيه) / 13. At what monthly price would it be a bargain? (EGP)").setRequired(false);
  q13.setValidation(FormApp.createTextValidation().requireNumberBetween(0, 100000).setHelpText('اكتب رقم بالجنيه / Enter a number in EGP').build());
  q13.setHelpText("جنايني يزور بيتك مرتين في الشهر ويرعى لحد ٥ شجرات، ويبعتلك صورة بعد كل زيارة، ولو شجرة ماتت تتزرع غيرها ببلاش. / A gardener visits your home twice a month to care for up to 5 trees, sends you a photo after every visit, and replaces any tree that dies for free.");
  var q14 = form.addTextItem().setTitle("١٤. بكام في الشهر تبتدي تحس إنها غالية بس ممكن تفكر فيها؟ (جنيه) / 14. At what monthly price would it start to feel expensive, but you'd still consider it? (EGP)").setRequired(false);
  q14.setValidation(FormApp.createTextValidation().requireNumberBetween(0, 100000).setHelpText('اكتب رقم بالجنيه / Enter a number in EGP').build());
  q14.setHelpText("جنايني يزور بيتك مرتين في الشهر ويرعى لحد ٥ شجرات، ويبعتلك صورة بعد كل زيارة، ولو شجرة ماتت تتزرع غيرها ببلاش. / A gardener visits your home twice a month to care for up to 5 trees, sends you a photo after every visit, and replaces any tree that dies for free.");
  var q15 = form.addTextItem().setTitle("١٥. بكام في الشهر هتكون غالية جدًا ومش هتشتريها؟ (جنيه) / 15. At what monthly price would it be too expensive to consider? (EGP)").setRequired(false);
  q15.setValidation(FormApp.createTextValidation().requireNumberBetween(0, 100000).setHelpText('اكتب رقم بالجنيه / Enter a number in EGP').build());
  q15.setHelpText("جنايني يزور بيتك مرتين في الشهر ويرعى لحد ٥ شجرات، ويبعتلك صورة بعد كل زيارة، ولو شجرة ماتت تتزرع غيرها ببلاش. / A gardener visits your home twice a month to care for up to 5 trees, sends you a photo after every visit, and replaces any tree that dies for free.");
  var q16 = form.addCheckboxItem().setTitle("١٦. بتحب تدفع إزاي؟ / 16. How do you prefer to pay?").setRequired(false);
  var q17 = form.addParagraphTextItem().setTitle("١٧. آخر مرة شجرة أو نبات مات عندك، إيه اللي حصل وإيه أكتر حاجة ضايقتك؟ / 17. The last time a tree or plant died at your home, what happened and what frustrated you most?").setRequired(false);
  var pOrg = form.addPageBreakItem().setTitle("أسئلة للجهات والشركات / Questions for organisations");
  var q18 = form.addParagraphTextItem().setTitle("١٨. الشجر واللاندسكيب بيترعى إزاي عندكم دلوقتي؟ (مين، كل قد إيه، بكام) / 18. How are trees and landscaping looked after in your organisation today? (who, how often, cost)").setRequired(false);
  var q19 = form.addMultipleChoiceItem().setTitle("١٩. ميزانية رعاية الشجر واللاندسكيب في السنة تقريبًا / 19. Approximate yearly budget for tree and landscape care").setRequired(false);
  var q20 = form.addParagraphTextItem().setTitle("٢٠. إيه أكبر مشكلة في رعاية الشجر عندكم؟ آخر مرة حصلت إمتى؟ / 20. What is the biggest problem with tree care for you? When did it last happen?").setRequired(false);
  var pFollow = form.addPageBreakItem().setTitle("خطوة أخيرة / One last step");
  var q21 = form.addMultipleChoiceItem().setTitle("٢١. تحب نتواصل معاك لمعاينة مجانية لما نبدأ في منطقتك؟ / 21. Would you like a free site visit when we start in your area?").setRequired(false);
  var q22 = form.addMultipleChoiceItem().setTitle("٢٢. مستعد لمكالمة ١٥ دقيقة مع مؤسس المشروع؟ / 22. Are you open to a 15-minute call with the founder?").setRequired(false);
  var q23 = form.addTextItem().setTitle("٢٣. رقم واتساب (اختياري) / 23. WhatsApp number (optional)").setRequired(false);
  q23.setHelpText("هيُستخدم للتواصل بخصوص المشروع بس / Used only to contact you about this project");
  var q24 = form.addMultipleChoiceItem().setTitle("٢٤. توافق إن دكتورة المادة تتواصل معاك للتأكد إن الاستبيان ده حقيقي؟ / 24. Do you agree that the course instructor may contact you to verify this response is real?").setRequired(true);

  // Branching: consent 'No' ends the form; groups A-B go to the homeowner page, C-F to the organisation page.
  q0.setChoices([q0.createChoice("موافق، أكمل / I agree, continue", FormApp.PageNavigationType.CONTINUE), q0.createChoice("غير موافق / I do not agree", FormApp.PageNavigationType.SUBMIT)]);
  q1.setChoices([
    q1.createChoice("أ. صاحب فيلا أو تاون هاوس أو توين هاوس / A. Villa, townhouse or twin-house owner", pHome),
    q1.createChoice("ب. صاحب شقة بجنينة أو روف أو رصيف قدامها / B. Apartment owner with a garden, roof or sidewalk strip", pHome),
    q1.createChoice("ج. إدارة كمبوند أو فاسيليتي أو لاندسكيب / C. Compound, facility or landscape management", pOrg),
    q1.createChoice("د. جنايني أو مشتل أو شركة لاندسكيب / D. Gardener, nursery or landscaping company", pOrg),
    q1.createChoice("هـ. شركة (استدامة/CSR) أو مدرسة / E. Company (sustainability/CSR) or school", pOrg),
    q1.createChoice("و. حي أو جمعية أو مبادرة تشجير / F. District, NGO or greening initiative", pOrg)
  ]);
  pOrg.setGoToPage(pFollow);   // after the homeowner page, skip the organisation page

  // Choices for the other questions
  q2.setChoiceValues(["التجمع الخامس / Fifth Settlement", "التجمع الأول / First Settlement", "الرحاب / Al Rehab", "النرجس / El Narges", "الياسمين / El Yasmeen", "القطامية / Katameya", "مدينتي / Madinaty", "الشروق / El Shorouk", "المستقبل / Mostakbal City", "مدينة نصر / مصر الجديدة – Nasr City / Heliopolis", "المعادي / Maadi", "الشيخ زايد / ٦ أكتوبر – Sheikh Zayed / 6th of October", "مكان آخر / Somewhere else"]);
  q3.setChoiceValues(["فيلا / تاون هاوس / توين هاوس – Villa / townhouse / twin house", "شقة بجنينة أرضي – Ground-floor apartment with garden", "شقة بروف أو رصيف قدامها – Apartment with roof or sidewalk strip", "شقة من غير أي مساحة خارجية – Apartment with no outdoor space", "لا ينطبق (جهة/شركة) – Not applicable (organisation)"]);
  q4.setChoiceValues(["أقل من سنة / < 1 year", "١–٣ سنين / 1–3 years", "٣–٥ سنين / 3–5 years", "أكتر من ٥ / > 5 years", "لا ينطبق / N/A"]);
  q5.setChoiceValues(["أيوه، جوه البيت (جنينة/روف/مدخل) / Yes, inside (garden/roof/entrance)", "أيوه، بره على الرصيف / Yes, outside on the sidewalk", "الاتنين / Both", "لأ / No"]);
  q7.setChoiceValues(["مشتل / Nursery", "شركة لاندسكيب / Landscaping company", "الكمبوند أو الحي / Compound or district", "هدية أو مبادرة / Gift or initiative", "مكانش فيه / Not applicable"]);
  q8.setChoiceValues(["عايشة وكويسة / Alive and healthy", "عايشة بس ضعيفة / Alive but weak", "ماتت في أول سنة / Died within the first year", "ماتت بعد كده / Died later", "مش عارف / Don't know", "مزرعتش / Didn't plant"]);
  q9.setChoiceValues(["أنا أو العيلة / Me or family", "البواب / The doorman (bawab)", "جنايني باليومية أو بالشهر / A freelance gardener", "شركة لاندسكيب / A landscaping company", "الكمبوند / The compound", "محدش / Nobody"]);
  q10.setChoiceValues(["مبدفعش / I don't pay anyone", "أقل من ٥٠٠ ج / < EGP 500", "٥٠٠–١٠٠٠ ج / EGP 500–1,000", "١٠٠٠–٢٠٠٠ ج / EGP 1,000–2,000", "٢٠٠٠–٤٠٠٠ ج / EGP 2,000–4,000", "أكتر من ٤٠٠٠ ج / > EGP 4,000"]);
  q11.setChoiceValues(["ولا مرة / Never", "١–٢ / 1–2 times", "٣–٥ / 3–5 times", "أكتر من ٥ / More than 5", "لا ينطبق / N/A"]);
  q16.setChoiceValues(["كارت بنك / Bank card", "إنستاباي / InstaPay", "فوري / Fawry", "محفظة موبايل / Mobile wallet", "كاش / Cash"]);
  q19.setChoiceValues(["أقل من ١٠٠ ألف / < EGP 100k", "١٠٠–٥٠٠ ألف / EGP 100–500k", "٥٠٠ ألف – ٢ مليون / EGP 0.5–2M", "أكتر من ٢ مليون / > EGP 2M", "مش عارف / Don't know"]);
  q21.setChoiceValues(["أيوه، احجزلي / Yes, book me", "ممكن / Maybe", "لأ / No"]);
  q22.setChoiceValues(["أيوه / Yes", "لأ / No"]);
  q24.setChoiceValues(["أيوه / Yes", "لأ / No"]);

  // Response spreadsheet
  var ss = SpreadsheetApp.create('Fasilty – Survey responses (raw)');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  Logger.log('Share this link with respondents: ' + form.getPublishedUrl());
  Logger.log('Edit the form: ' + form.getEditUrl());
  Logger.log('Responses spreadsheet: ' + ss.getUrl());
}
