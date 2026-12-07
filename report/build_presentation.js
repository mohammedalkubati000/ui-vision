// Builds report/UI-Vision_Presentation.pptx. Numbers come from results/metrics.json and report/report_data.json.
const fs = require("fs"), path = require("path");
const pptxgen = require("pptxgenjs");
const SK = process.env.PPTX_SKILL_DIR;
const { applyTheme } = require(path.join(SK, "scripts/apply_theme.js"));
const root = path.join(__dirname, "..");
const MET = JSON.parse(fs.readFileSync(path.join(root, "results/metrics.json"), "utf8")).metrics;
const RD = JSON.parse(fs.readFileSync(path.join(__dirname, "report_data.json"), "utf8"));
const acc = (s, k) => Math.round(MET.find(r => r.split === s && r.model === k).accuracy * 100);

const THEME = { name: "UI-Vision", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "111827", lt1: "FFFFFF", dk2: "1E3A8A", lt2: "EEF2F7", accent1: "2563EB", accent2: "D97706",
    accent3: "0F766E", accent4: "B91C1C", accent5: "64748B", accent6: "7C3AED", hlink: "2563EB", folHlink: "7C3AED" } };
const HX = THEME.colors;
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "UI-Vision presentation"; pres.author = "Mohammed Alkubati";
const C = pres.SchemeColor;

pres.defineSlideMaster({ title: "TITLE", background: { color: HX.dk1 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.2, w: 8.8, h: 0.9, fontSize: 48, bold: true, color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } }] });
pres.defineSlideMaster({ title: "CONTENT", background: { color: HX.lt1 }, slideNumber: { x: 9.0, y: 5.25, w: 0.5, h: 0.25, fontSize: 10, color: C.accent5 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.75, fontSize: 32, bold: true, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } }] });

let n = 0;
const slide = (master, title, section, notes) => {
  const s = pres.addSlide({ masterName: master, sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
};
const T = (s, text, o) => s.addText(text, { isTextBox: true, fontFace: THEME.bodyFontFace, color: C.text1, margin: 0, ...o });
const card = (s, x, y, w, h, name, fill) => s.addShape(pres.ShapeType.roundRect, { x, y, w, h, rectRadius: 0.08, fill: { color: fill || C.background2 }, line: { color: C.background2, width: 0 }, objectName: name });
const pic = (s, file, x, y, w, h, alt) => s.addImage({ path: path.join(root, file), x, y, w, h, altText: alt });

pres.addSection({ title: "Introduction" });
// 1 Title
{ const s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Introduction" });
  s.addText("UI-Vision", { placeholder: "title" });
  T(s, "Automated design-to-code visual match and mismatch classifier", { x: 0.6, y: 2.2, w: 8.8, h: 0.8, fontSize: 24, color: C.background1, valign: "top" });
  T(s, "Mohammed Alkubati  |  ID 221120353", { x: 0.6, y: 3.2, w: 8.8, h: 0.4, fontSize: 20, bold: true, color: C.background1 });
  T(s, "COMP 491 Computer Vision, individual project", { x: 0.6, y: 3.65, w: 8.8, h: 0.35, fontSize: 16, color: C.background2 });
  T(s, "Instructor: Dr. Mohammed Al Gabri  |  November to December 2026", { x: 0.6, y: 4.0, w: 8.8, h: 0.35, fontSize: 16, color: C.background2 });
  s.addNotes("Introduce yourself and the project: an individual COMP 491 project. One sentence on the idea: a tool that compares a design screenshot with a coded-page screenshot and says whether they match. Say up front that the evidence is limited (synthetic data) and that you will be careful with the claims.");
}
// 2 Problem and beneficiary
{ const s = slide("CONTENT", "The problem and who benefits", "Introduction",
  "The real-world problem: developers implement Figma designs by hand and then compare them with the result by eye. Small deviations in spacing, weight, colour or size are easy to miss and slow to find. The beneficiaries are front-end developers and UI/UX designers, who spend time on this visual QA. The problem and beneficiary were discussed with the instructor, who accepted them orally, as stated by the student.");
  card(s, 0.5, 1.3, 4.3, 2.9, "problem card");
  T(s, "Real-world problem", { x: 0.75, y: 1.45, w: 3.8, h: 0.4, fontSize: 20, bold: true, color: C.accent1 });
  T(s, [{ text: "Developers rebuild designs by hand", options: { bullet: true, breakLine: true } },
    { text: "Visual bugs are small: padding, font weight, colour, corner radius, font size", options: { bullet: true, breakLine: true } },
    { text: "Checking by eye is slow and error-prone", options: { bullet: true } }], { x: 0.75, y: 1.95, w: 3.85, h: 2.15, fontSize: 16, valign: "top", paraSpaceAfter: 8 });
  card(s, 5.2, 1.3, 4.3, 2.9, "beneficiary card");
  T(s, "Beneficiaries", { x: 5.45, y: 1.45, w: 3.8, h: 0.4, fontSize: 20, bold: true, color: C.accent1 });
  T(s, [{ text: "Front-end developers", options: { bullet: true, breakLine: true } },
    { text: "UI/UX designers reviewing an implementation", options: { bullet: true, breakLine: true } },
    { text: "Intended use: a triage aid that flags pairs for a human to check, not a replacement for review", options: { bullet: true } }], { x: 5.45, y: 1.95, w: 3.85, h: 2.15, fontSize: 16, valign: "top", paraSpaceAfter: 8 });
}
// 3 Solution idea
{ const s = slide("CONTENT", "The idea: compare two images", "Introduction",
  "The user gives two images: the design and a screenshot of the coded page. Two methods score the pair: a classical SSIM threshold and a Siamese ResNet18. Both return High Match or Visual Mismatch. They are exposed through a FastAPI endpoint and a Next.js dashboard. The core question is where classical SSIM fails and whether a small CNN does better.");
  pic(s, "report/figures/fig_architecture.png", 0.5, 1.25, 9.0, 2.82, "Pipeline: data generation, split by component, SSIM and Siamese ResNet18, verdict, API and dashboard");
  T(s, "Core question: where does SSIM fail, and does a small Siamese CNN do better on a component type it has never seen?", { x: 0.5, y: 4.3, w: 9.0, h: 0.7, fontSize: 18, bold: true, color: C.accent1, valign: "top" });
}
pres.addSection({ title: "Data and methods" });
// 4 Data
{ const s = slide("CONTENT", "Data: synthetic and generated", "Data and methods",
  "All images are synthetic: Chromium screenshots of six small HTML components, driven by five CSS variables. The design image is the component with default values; the code image is the same component after changing the variables. Small changes about one pixel are labelled match; clearly visible changes are labelled mismatch. Labels come from the generator, not from people. There is only one design image per component, and many pairs render identically, which matters later.");
  const stats = [["600", "image pairs"], ["1,200", "PNG images"], ["6", "components"], ["1", "design image per component"]];
  stats.forEach((st, i) => { const x = 0.5 + i * 2.28;
    card(s, x, 1.3, 2.1, 1.35, "stat " + st[1]);
    T(s, st[0], { x, y: 1.4, w: 2.1, h: 0.7, fontSize: 40, bold: true, color: C.accent1, align: "center", fontFace: THEME.headFontFace });
    T(s, st[1], { x, y: 2.1, w: 2.1, h: 0.45, fontSize: 14, align: "center" }); });
  T(s, [{ text: "Components: card, button, navbar, alert, form, profile (five CSS variables: padding, colour, weight, radius, font size)", options: { bullet: true, breakLine: true } },
    { text: "Match: tiny perturbations (about ±1 px, ±3 RGB, ±0.5 px font size)", options: { bullet: true, breakLine: true } },
    { text: "Mismatch: one or two visible changes (a colour far from the base, weights, 20 px text, large padding)", options: { bullet: true, breakLine: true } },
    { text: "Labels come from the generator, not from human judgement", options: { bullet: true } }], { x: 0.5, y: 2.95, w: 9.0, h: 2.1, fontSize: 16, valign: "top", paraSpaceAfter: 6 });
}
// 5 Methods
{ const s = slide("CONTENT", "Two methods compared", "Data and methods",
  "Method one, SSIM: convert both images to grayscale and compute structural similarity; call it a match if the score is at least 0.921. The threshold was derived from the training and validation data only. Method two, the Siamese ResNet18: a shared ResNet18 backbone initialised from ImageNet embeds both images; the head looks at the absolute difference and the product of the two feature vectors and outputs match or mismatch. Training: AdamW, learning rate 1e-4, batch 16, 8 epochs, on CPU, BatchNorm kept in evaluation mode after an early run collapsed to one class. The best epoch was picked on validation; the training log was not saved.");
  card(s, 0.5, 1.3, 4.3, 2.9, "ssim card");
  T(s, "SSIM baseline", { x: 0.75, y: 1.45, w: 3.8, h: 0.4, fontSize: 20, bold: true, color: C.accent2 });
  T(s, [{ text: "Grayscale, structural similarity", options: { bullet: true, breakLine: true } },
    { text: "Match if SSIM ≥ 0.921", options: { bullet: true, breakLine: true } },
    { text: "Threshold from train + validation only", options: { bullet: true, breakLine: true } },
    { text: "No training, one number per pair", options: { bullet: true } }], { x: 0.75, y: 1.95, w: 3.85, h: 2.15, fontSize: 16, valign: "top", paraSpaceAfter: 8 });
  card(s, 5.2, 1.3, 4.3, 2.9, "cnn card");
  T(s, "Siamese ResNet18", { x: 5.45, y: 1.45, w: 3.8, h: 0.4, fontSize: 20, bold: true, color: C.accent1 });
  T(s, [{ text: "Shared ResNet18, ImageNet start", options: { bullet: true, breakLine: true } },
    { text: "Head on |fa − fb| and fa·fb", options: { bullet: true, breakLine: true } },
    { text: "AdamW, 8 epochs, batch 16, CPU", options: { bullet: true, breakLine: true } },
    { text: "BatchNorm frozen; best epoch on validation", options: { bullet: true } }], { x: 5.45, y: 1.95, w: 3.85, h: 2.15, fontSize: 16, valign: "top", paraSpaceAfter: 8 });
}
// 6 Split
{ const s = slide("CONTENT", "Split by component type", "Data and methods",
  "The split is by component, so each evaluation set is a component the model never saw in training: train on card, button and navbar; validation on alert; test on form; hold-out on profile. Be honest about the quality of each split. Validation chose the best epoch, so it is optimistic. The test split was used for error analysis and for designing the hybrid rule, so it is contaminated. The hold-out profile component was added later and nothing was tuned on it: it is the cleanest split, but it is a single component with a single design.");
  const hd = (t) => ({ text: t, options: { bold: true, fill: { color: "DCE6F5" }, color: HX.dk1 } });
  const rows = [[hd("Split"), hd("Components"), hd("Pairs"), hd("How it was used")],
    ["Train", "card, button, navbar", "300", "Training"],
    ["Validation", "alert", "100", "Best epoch chosen here (optimistic)"],
    ["Test", "form", "100", "Used in error analysis and hybrid design (contaminated)"],
    [{ text: "Hold-out", options: { bold: true } }, { text: "profile", options: { bold: true } }, { text: "100", options: { bold: true } }, { text: "Added later, nothing tuned on it (cleanest)", options: { bold: true } }]];
  s.addTable(rows, { x: 0.5, y: 1.3, w: 9.0, colW: [1.5, 2.4, 0.9, 4.2], fontSize: 15, fontFace: THEME.bodyFontFace, color: HX.dk1, border: { type: "solid", pt: 0.75, color: "B8C4D6" }, rowH: 0.5, valign: "middle" });
  T(s, "Also: rendering depends only on the CSS values, so many rows are identical images. Distinct pairs per 100 rows: 63 (validation), 57 (test), 63 (hold-out).", { x: 0.5, y: 4.05, w: 9.0, h: 0.8, fontSize: 16, valign: "top" });
}
pres.addSection({ title: "Results" });
// 7 Results chart
{ const s = slide("CONTENT", "Accuracy on three splits", "Results",
  "Raw accuracy on 100 pairs per split. Validation: CNN 97 against SSIM 80, but validation picked the best epoch, so this is optimistic. Test: SSIM 87 against CNN 84, and the test split is contaminated. Hold-out, the cleanest split: CNN 81 against SSIM 74. The exploratory hybrid rule, match only if both agree, scored 89, 99 and 80, but it was designed after seeing test errors, so the 99 is not trustworthy and on hold-out it does not beat the CNN.");
  s.addChart(pres.charts.BAR, [
    { name: "SSIM", labels: ["Validation", "Test", "Hold-out"], values: [acc("val", "SSIM"), acc("test", "SSIM"), acc("holdout", "SSIM")] },
    { name: "CNN", labels: ["Validation", "Test", "Hold-out"], values: [acc("val", "CNN"), acc("test", "CNN"), acc("holdout", "CNN")] }],
    { x: 0.4, y: 1.2, w: 5.6, h: 3.8, barDir: "col", barGrouping: "clustered", chartColors: [HX.accent2, HX.accent1], showLegend: true, legendPos: "b", legendFontSize: 12, legendFontFace: "+mn-lt",
      showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 12, dataLabelFontFace: "+mn-lt", dataLabelColor: HX.dk1, valAxisMinVal: 0, valAxisMaxVal: 100, valAxisLabelFontSize: 11, valAxisLabelFontFace: "+mn-lt", valAxisLabelColor: HX.accent5, catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", catAxisLabelColor: HX.dk1,
      valGridLine: { color: "E2E8F0", size: 0.75 }, catGridLine: { style: "none" }, showTitle: true, title: "Accuracy (%), 100 pairs per split", titleFontSize: 13, titleFontFace: "+mn-lt", titleColor: HX.dk1, barGapWidthPct: 60 });
  card(s, 6.3, 1.3, 3.2, 3.0, "reading card");
  T(s, "How to read it", { x: 6.5, y: 1.4, w: 2.8, h: 0.4, fontSize: 18, bold: true, color: C.accent1 });
  T(s, [{ text: "Validation: optimistic (epoch chosen here)", options: { bullet: true, breakLine: true } },
    { text: "Test: contaminated", options: { bullet: true, breakLine: true } },
    { text: "Hold-out: cleanest, one component", options: { bullet: true, breakLine: true } },
    { text: "Hybrid rule: exploratory, 80% on hold-out", options: { bullet: true } }], { x: 6.5, y: 1.85, w: 2.85, h: 2.3, fontSize: 14, valign: "top", paraSpaceAfter: 6 });
}
// 8 SSIM vs CNN
{ const hs = RD.stats.holdout;
  const s = slide("CONTENT", "SSIM versus CNN, no overclaiming", "Results",
  "On the hold-out the CNN is seven points ahead, 81 against 74, but the difference is not statistically significant: the paired exact McNemar test gives p of 0.30 and the 95 percent intervals overlap. Counting only distinct rendered pairs the gap shrinks to 78 against 75. So we have no sufficient proof that the CNN beats SSIM. What we can say is that they make different mistakes: the CNN misses fewer bugs on the hold-out, 8 against 19 out of 50, but raises more false alarms, 11 against 7.");
  const hd = (t) => ({ text: t, options: { bold: true, fill: { color: "DCE6F5" }, color: HX.dk1 } });
  const rows = [[hd("Hold-out (profile)"), hd("SSIM"), hd("CNN")],
    ["Raw accuracy", "0.74", "0.81"],
    ["95% interval", hs.ci_ssim.replace("-", " to "), hs.ci_cnn.replace("-", " to ")],
    ["Distinct pairs only", hs.ssim_adj, hs.cnn_adj],
    ["Missed bugs (of 50)", "19", "8"],
    ["False alarms (of 50)", "7", "11"]];
  s.addTable(rows, { x: 0.5, y: 1.3, w: 5.6, colW: [2.6, 1.5, 1.5], fontSize: 15, fontFace: THEME.bodyFontFace, color: HX.dk1, border: { type: "solid", pt: 0.75, color: "B8C4D6" }, rowH: 0.45, valign: "middle", align: "left" });
  card(s, 6.4, 1.3, 3.1, 3.0, "verdict card", C.dk2 ? C.background2 : C.background2);
  T(s, "Paired test", { x: 6.6, y: 1.4, w: 2.7, h: 0.35, fontSize: 18, bold: true, color: C.accent1 });
  T(s, "p = " + hs.p.toFixed(2), { x: 6.6, y: 1.8, w: 2.7, h: 0.75, fontSize: 44, bold: true, color: C.text1, fontFace: THEME.headFontFace });
  T(s, "No sufficient proof that the CNN beats SSIM. The methods fail differently.", { x: 6.6, y: 2.75, w: 2.75, h: 1.9, fontSize: 16, valign: "top" });
}
// 9 Different mistakes
{ const s = slide("CONTENT", "They make different mistakes", "Results",
  "These are the confusion matrices. Mismatch is the positive class. The two methods are complementary: SSIM missed all 22 border-radius changes and 8 of 17 background-colour changes, while the CNN missed none of them. The CNN missed 12 of 16 font-weight changes and all six 20 pixel font-size changes, where SSIM missed 6 and none. These counts are rows including duplicates, so treat them as indications.");
  pic(s, "report/figures/fig_confusion.png", 0.4, 1.25, 5.6, 2.96, "Confusion matrices for SSIM and the CNN on validation, test and hold-out");
  T(s, "Rows: true label. Columns: prediction.", { x: 0.4, y: 4.3, w: 5.6, h: 0.3, fontSize: 12, color: C.accent5 });
  card(s, 6.3, 1.3, 3.2, 3.0, "strengths card");
  T(s, "Missed by each method", { x: 6.5, y: 1.4, w: 2.85, h: 0.35, fontSize: 16, bold: true, color: C.accent1 });
  T(s, [{ text: "Border radius: SSIM 22 of 22, CNN 0", options: { bullet: true, breakLine: true } },
    { text: "Background colour: SSIM 8 of 17, CNN 0", options: { bullet: true, breakLine: true } },
    { text: "Font weight: CNN 12 of 16, SSIM 6", options: { bullet: true, breakLine: true } },
    { text: "20 px font size: CNN 6 of 6, SSIM 0", options: { bullet: true } }], { x: 6.5, y: 1.85, w: 2.85, h: 2.3, fontSize: 14, valign: "top", paraSpaceAfter: 6 });
}
pres.addSection({ title: "Errors and limits" });
// 10 Reviewed error examples
{ const s = slide("CONTENT", "Reviewed error cases", "Errors and limits",
  "The CNN made 38 errors that collapse into 27 cases. Claude made the first inspection; the student then reviewed all 27 with ChatGPT and approved a note for each. By those notes, 13 cases show clear differences, 13 show subtle or very slight ones, and one duplicates a clear case. Here are four examples. E24: the name is much bolder in the code, a clear missed bug. E27: the text is smaller, clear. E12: the card is smaller with tighter padding, clear. E16: the code card is only two pixels smaller, a very slight difference the student could hardly see, yet the CNN flagged it as a mismatch: a false alarm.");
  const items = [
    ["E24  Missed bug: name much bolder (clear)", "dataset/samples/profile_0003", 348, 88, 348, 88],
    ["E27  Missed bug: text smaller (clear)", "dataset/samples/profile_0039", 348, 88, 348, 88],
    ["E12  Missed bug: card smaller, tighter padding (clear)", "dataset/samples/form_0075", 348, 154, 312, 118],
    ["E16  False alarm: card 2 px smaller (very slight)", "dataset/samples/profile_0014", 348, 88, 346, 86]];
  const k = 2.15 / 348;
  items.forEach((it, i) => { const col = i % 2, row = Math.floor(i / 2);
    const x0 = 0.5 + col * 4.6, y0 = 1.2 + row * 1.85;
    T(s, it[0], { x: x0, y: y0, w: 4.4, h: 0.3, fontSize: 13, bold: true });
    T(s, "DESIGN", { x: x0, y: y0 + 0.32, w: 2.1, h: 0.22, fontSize: 10, color: C.accent5 });
    T(s, "CODE", { x: x0 + 2.25, y: y0 + 0.32, w: 1.95, h: 0.22, fontSize: 10, color: C.accent5 });
    s.addImage({ path: path.join(root, it[1] + "_design.png"), x: x0, y: y0 + 0.56, w: it[2] * k, h: it[3] * k, altText: it[0] + " design image" });
    s.addImage({ path: path.join(root, it[1] + "_code.png"), x: x0 + 2.25, y: y0 + 0.56, w: it[4] * k, h: it[5] * k, altText: it[0] + " code image" }); });
  T(s, "All 27 cases: 13 clear or very clear, 13 subtle or very slight, 1 duplicate of a clear case (review_gallery/REVIEW_LOG.md)", { x: 0.5, y: 4.95, w: 8.4, h: 0.3, fontSize: 12, color: C.accent5 });
}
// 11 Limits
{ const s = slide("CONTENT", "Limits and the duplicate-image problem", "Errors and limits",
  "Be direct about the limits. The data are synthetic and there is one design image per component, so each evaluation split tests a single layout. Many rows are identical renders: 63, 57 and 63 distinct pairs per 100. The review showed that the 27 error cases are not 27 independent examples: all 15 hold-out cases from E13 to E27 share one design image, E22 and E23 are byte-identical, E21 and E26 are similar, and E25 is nearly identical to E19 and E20. Labels are generated, test is contaminated, there was one training run, no real Figma exports were tested, no data licence is documented, and the licence of the torchvision weights file was not verified.");
  const L = [["Synthetic data, one design per component", "Each split tests a single layout"],
    ["Duplicates", "63 / 57 / 63 distinct pairs per 100; E13 to E27 share one design image; E22 and E23 are byte-identical"],
    ["Generated labels", "Not human judgements; some ±1 px changes are labelled match"],
    ["Evidence limits", "Test contaminated; one training run; no real Figma or web inputs; licences not documented or verified"]];
  L.forEach((r, i) => { const y = 1.25 + i * 0.92;
    card(s, 0.5, y, 9.0, 0.8, "limit card " + (i + 1));
    T(s, r[0], { x: 0.7, y: y + 0.06, w: 2.9, h: 0.68, fontSize: 15, bold: true, color: C.accent1, valign: "middle" });
    T(s, r[1], { x: 3.7, y: y + 0.06, w: 5.6, h: 0.68, fontSize: 14, valign: "middle" }); });
}
pres.addSection({ title: "Conclusion" });
// 12 Conclusion
{ const s = slide("CONTENT", "Conclusion and future work", "Conclusion",
  "Summary: on synthetic data the CNN and SSIM have different strengths. The CNN catches border-radius and colour changes that SSIM misses; it misses some weight and font-size changes and raised false alarms on one unseen component. We cannot claim the CNN is better overall. Future work: human-labelled pairs from real Figma and web screenshots, more designs per component, a larger de-duplicated hold-out, training with saved logs, and replacing the dashboard wording Production Ready.");
  card(s, 0.5, 1.3, 4.3, 3.5, "conclusion card");
  T(s, "What we found", { x: 0.75, y: 1.45, w: 3.8, h: 0.4, fontSize: 20, bold: true, color: C.accent1 });
  T(s, [{ text: "Different strengths: CNN on colour and corners, SSIM on weight and size", options: { bullet: true, breakLine: true } },
    { text: "No proof the CNN is better overall (hold-out p = 0.30)", options: { bullet: true, breakLine: true } },
    { text: "A triage aid for human review", options: { bullet: true } }], { x: 0.75, y: 1.95, w: 3.85, h: 2.15, fontSize: 16, valign: "top", paraSpaceAfter: 8 });
  card(s, 5.2, 1.3, 4.3, 3.5, "future card");
  T(s, "Future work", { x: 5.45, y: 1.45, w: 3.8, h: 0.4, fontSize: 20, bold: true, color: C.accent1 });
  T(s, [{ text: "Real Figma and website pairs, human-labelled", options: { bullet: true, breakLine: true } },
    { text: "More designs per component; larger de-duplicated hold-out", options: { bullet: true, breakLine: true } },
    { text: "Repeated seeds and saved training logs", options: { bullet: true, breakLine: true } },
    { text: "Replace the dashboard wording \"Production Ready\"", options: { bullet: true } }], { x: 5.45, y: 1.95, w: 3.85, h: 2.15, fontSize: 16, valign: "top", paraSpaceAfter: 8 });
}
// 13 AI usage
{ const s = slide("CONTENT", "AI usage, stated openly", "Conclusion",
  "Transparency slide. Two AI tools were used. Claude wrote the code, scripts, components, dashboard, README and report drafts, did the audit and analysis, made the first inspection of the error cases and wrote text reports for cases E11 to E27. ChatGPT helped review the project and results, write prompts and review the error cases with the student. The student ran the commands and scripts, made the decisions and approved each stage, and reviewed the 27 error cases with ChatGPT, but did not write the Python scripts himself. Model versions of the earlier sessions were not recorded. Full log: AI_USAGE.md and the AI Usage Log in the report.");
  const cols = [["Claude (Anthropic)", "Wrote the code, scripts, components, dashboard and document drafts. First inspection of the error cases; text reports for E11 to E27", C.accent1],
    ["ChatGPT (OpenAI)", "Helped review the project and results, write prompts, and review the 27 error cases with the student", C.accent3],
    ["The student", "Ran the commands and scripts, made the decisions, reviewed and approved the 27 notes. Did not write the Python scripts", C.accent2]];
  cols.forEach((c, i) => { const x = 0.5 + i * 3.075;
    card(s, x, 1.3, 2.85, 2.6, "ai card " + (i + 1));
    T(s, c[0], { x: x + 0.2, y: 1.45, w: 2.5, h: 0.45, fontSize: 18, bold: true, color: c[2] });
    T(s, c[1], { x: x + 0.2, y: 2.0, w: 2.5, h: 1.8, fontSize: 14, valign: "top" }); });
  T(s, "Only these two AI tools were used. Model versions of earlier sessions were not recorded. Details: AI_USAGE.md and the report.", { x: 0.5, y: 4.15, w: 9.0, h: 0.6, fontSize: 14, valign: "top" });
}

(async () => {
  const f = path.join(__dirname, "UI-Vision_Presentation.pptx");
  await pres.writeFile({ fileName: f });
  await applyTheme(f, THEME);
  console.log("ok", fs.statSync(f).size);
})();
