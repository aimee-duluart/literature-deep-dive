# -*- coding: utf-8 -*-
# Literature Deep Dive ISSUE 005 (16-22 Nov 2026). Links: [[text|url]].
# Every item checked on 23 Nov 2026 against Crossref / OpenAlex / EcoEvoRxiv / publisher or organiser page (research/meta.json); numbers come from abstracts or source pages only.
import sys; sys.path.insert(1, '/workspace/amy-digest/buildtools')
from config import view_url
from house_style import signoff_lines
NUM = "005"
SUBJECT = "Literature Deep Dive #5: AI-built food webs, few-shot reef photos and leaky birdsong"
TITLE = "Literature Deep Dive"
KICKER = "ISSUE 005 · 23 NOV 2026"
GREETING = "Hi Mermaid Queen! 🐠"
TAGLINE = "your weekly dip into reef science, interactions & AI 🐚💗"
VIEW_URL = view_url(NUM)
TOPRIGHT = "Issue 005 · 16–22 Nov"
PREHEADER = "An AI-assisted food web for 312 lake taxa, frozen foundation models that classify seafloor photos from a handful of labels, birdsong models that learned the recordist, and five Catch-up classics from multi-animal DeepLabCut to the 2016 bleaching."
D = "/workspace/amy-digest/issue-005/"
OUT_COMPACT = D + "issue-005-compact.html"
OUT_FULL = D + "issue-005.html"
OUT_TXT = D + "issue-005.txt"

INTRO = [
 "Issue five covers 16–22 Nov 2026. Every item was checked against its DOI, preprint server or organiser page, and I've said where I could only read the abstract.",
 "The headline act is an <b>AI-assisted metaweb</b>: who-eats-whom for 312 lake taxa, inferred from eDNA and validated against experts. Then a few-shot study finds that a <i>small</i> frozen foundation model with a simple linear classifier on top does very well on seafloor photos, which is this week's explainer. And last week's leakage story has a sequel: bird-sound models that look near-perfect on random splits turn out to have learned the <i>recordist</i>.",
 "Also: where to put marine protected areas if you care about coral evolution, fish and nutrients deciding which corals recover after heatwaves, rhino “message boards” mapped from the air, and COP31 ending with its ocean text lost.",
 "Deadline alert: FSBI travel grants close Tue 1 Dec, and the AI4OCEAN winter school wants applications by 20 Dec.",
]
KEY_PILLS = [("PREPRINT", "not peer reviewed"), ("PEER REVIEWED", "journal published"), ("ICYMI", "older than this week")]

SECTIONS = [
dict(title="The headline act", sub="who eats whom, and who cleans whom", items=[
 dict(kind="main", tags=[("PEER REVIEWED",1),("METHODS / TOOL",0)],
  head="An AI-assisted metaweb turns lake eDNA into food webs, and the webs aren't random",
  byline="Stewart, Shchapov, Cervantes-Loreto … Wood &amp; Pearman (9 authors) · Journal of Animal Ecology · 18 Nov 2026",
  body=[
   "eDNA tells you who is in a lake, not who eats whom. A <b>metaweb</b> fills the gap: a regional list of every plausible trophic link, which you then filter down to the species found at each site. Building one by hand from the literature is slow, especially for small, overlooked consumers. So the authors built an <b>AI-assisted workflow</b> to infer predator–prey links among a regional pool of <b>312 freshwater taxa</b> from New Zealand lake eDNA, and validated it against expert assessment.",
   "They made two versions: a strict <b>high-confidence-link</b> network and a broader <b>all-consumers</b> network. Local food webs for <b>15 lakes</b> had significantly higher connectance and mean trophic level than null-model assemblages, so trophic interactions constrain which species end up together. The effect was stronger in the high-confidence web. Food-web metrics, especially <b>modularity</b>, tracked environmental gradients more sensitively than species richness did. The metaweb is released on Zenodo.",
  ],
  caveats="The abstract doesn't say which kind of AI does the inferring or how closely it agreed with the experts, and I couldn't get past the publisher's bot check to the full text, so read the methods before you borrow it. Metaweb links are <i>possible</i> interactions, and eDNA presence isn't co-occurrence in time and space.",
  why="It's the mirror image of your thesis. Your classifiers will <i>observe</i> interactions on video; a metaweb <i>predicts</i> which ones are possible. Put them together and observed edges can validate inferred ones (and vice versa), which is the “decode and map” idea in one figure.",
  arch=dict(title="From eDNA to food webs: AI-enabled metaweb construction for lakes which captures non-random species assemblies", realms=["Freshwater"], modalities=["eDNA"], tasks=["Interaction inference","Network construction"], study_type="Methods / tool", taxa=["Fish","Invertebrates","Multiple taxa"], methods=["AI-assisted link inference","metaweb","null models","eDNA metabarcoding"], topics=["food webs","trophic interactions","community assembly","New Zealand lakes"], relevance=3, found_by="B"),
  ref=[("doi:10.1111/1365-2656.70405","https://doi.org/10.1111/1365-2656.70405"),("metaweb data (Zenodo)","https://zenodo.org/records/23787146")]),
 dict(kind="short", tags=[("PEER REVIEWED",1),("ICYMI",0)], arch=dict(realms=["Coral reef","Marine"], modalities=["Video / imagery"], tasks=["Interaction classification","Behaviour classification"], study_type="Empirical / field", taxa=["Fish","Elasmobranchs"], methods=["video behavioural scoring"], topics=["cleaning mutualism","cleaner wrasse","manta rays","entanglement"], found_by="A"),
  label="ICYMI: entangled manta rays draw more cleaner wrasse (Behav Ecol, online 7 Oct).",
  text="Barr &amp; Abelson scored video of <b>278 cleaning events from 96 reef manta rays</b> at a Philippine cleaning station. Entangled mantas attracted significantly more <i>Labroides dimidiatus</i> than uninjured or previously injured ones. But once cleaning started, cleaner chases, client jolts and cleaning duration all rose with the <i>number of cleaners</i>, not with injury. Who turns up versus how it unfolds: a neat two-level spec for a cleaning classifier. [[doi:10.1093/beheco/arag125|https://doi.org/10.1093/beheco/arag125]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Terrestrial"], modalities=["Video / imagery"], tasks=["Interaction inference","Monitoring"], study_type="Empirical / field", taxa=["Mammals"], methods=["camera traps","diel activity overlap"], topics=["culling","temporal niche partitioning","predator–prey","human disturbance"], found_by="B"),
  label="Culling pushes predators into the night and away from gazelles (Biol Conserv, 19 Nov).",
  text="Preiss-Bloom … Dayan ran <b>60 camera-trap stations (5,997 trap nights)</b> across minefields, nature reserves and low- and high-culling pastures in the Golan Heights. Nocturnality rose along that disturbance gradient, driven by culled wolves, golden jackals and wild boar, squeezing carnivores and omnivores into more night-time overlap. Meanwhile overlap between the diurnal, endangered mountain gazelle and other mammals fell: predators and prey drifting apart in time. Activity overlap is a proxy, not an observed interaction, but it's the cheapest interaction signal a camera trap gives you. [[doi:10.1016/j.biocon.2026.112213|https://doi.org/10.1016/j.biocon.2026.112213]]"),
]),
dict(title="Multimodal AI and interaction networks", sub="three sensors, one dung heap", items=[
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Terrestrial"], modalities=["Remote sensing","Multimodal"], tasks=["Detection","Monitoring"], study_type="Empirical / field", taxa=["Mammals"], methods=["active learning","thermal imagery","LiDAR","RGB imagery"], topics=["rhino middens","ecosystem engineering","olfactory communication","Kruger"], found_by="B"),
  label="Rhino “message boards” mapped from the air with thermal, RGB and LiDAR (Remote Sens Ecol Conserv, 20 Nov).",
  text="Ressijac, Gordon &amp; Davies used coincident high-resolution <b>thermal, RGB and LiDAR</b> imagery, plus active learning, to detect rhino dung middens across large areas of Kruger National Park. Middens are where rhinos broadcast social scent cues, and they weren't placed at random: they sat near animal paths and water, in low vegetation cover, with no link to terrain. A tidy example of fusing modalities to find a cryptic trace of social behaviour. [[doi:10.1002/rse2.70122|https://doi.org/10.1002/rse2.70122]]"),
]),
dict(title="Bioacoustics and PAM", sub="calibrated birds, noisy rivers, slowing whales", items=[
 dict(kind="short", tags=[("PREPRINT",0),("METHODS / TOOL",0)], arch=dict(item_type="preprint", realms=["Terrestrial"], modalities=["Acoustics"], tasks=["Species detection","Monitoring"], study_type="Methods / tool", taxa=["Birds"], methods=["Bayesian calibration","occupancy models","BirdNET","R package"], topics=["classifier validation","false positives","uncertainty propagation"], found_by="B"),
  label="sheepdog: carry your classifier's uncertainty all the way into the occupancy model (EcoEvoRxiv, 22 Nov).",
  text="Provete, Piatti &amp; Sugai's R package turns reviewing detections into a sampling design with known inclusion probabilities, calibrates classifier scores into the probability of a true positive (Bayesian), checks that calibration against the reviewed clips, and hands posterior draws to a companion package, crywolf, for false-positive occupancy models. On 15 months of Common Pauraque recordings, both a custom classifier and BirdNET v2.4 matched the overall true-positive share but missed some months, and calibration was most of the uncertainty in the occupancy intercept. [[doi:10.32942/x2h99s|https://doi.org/10.32942/x2h99s]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Freshwater"], modalities=["Acoustics"], tasks=["Monitoring"], study_type="Empirical / field", methods=["sound-type extraction","ordination"], topics=["freshwater soundscapes","river health","land use"], found_by="B"),
  label="Every river has its own soundscape recipe (Remote Sens Ecol Conserv, 20 Nov).",
  text="Turlington … Sheldon extracted sound types semi-automatically from <b>23 streams</b> in South-East Queensland. Composition depended on stream class and order, upstream urban land use, riparian forest cover and site traits, and each stream mixed regionally shared sound types in its own way. That's the baseline you need before reading a soundscape change as a health change. [[doi:10.1002/rse2.70118|https://doi.org/10.1002/rse2.70118]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Marine"], modalities=["Acoustics"], tasks=["Monitoring"], study_type="Methods / tool", taxa=["Marine mammals"], methods=["TDOA bearing estimation","epoch folding","multipath suppression"], topics=["song rhythm","pygmy blue whale","long-term change"], found_by="B"),
  label="Untangling overlapping whale singers to time their rhythm (Sci Rep, 19 Nov).",
  text="Jancovich &amp; Rogers automate inter-call-interval measurement for underwater song: separate interleaved callers by bearing, suppress echo copies, then measure periodicity by epoch folding. Run on <b>25 years</b> of Chagos pygmy blue whale recordings, the population's interval is <b>decreasing over time</b>, while each individual stays rhythmically consistent within a bout. [[doi:10.1038/s41598-026-81020-z|https://doi.org/10.1038/s41598-026-81020-z]]"),
]),
dict(title="Coral reef ecology and conservation", sub="evolution, fish, nutrients and pixels", items=[
 dict(kind="main", tags=[("PEER REVIEWED",1),("MODELLING",0)],
  head="Where you put marine protected areas changes how corals evolve",
  byline="Forrest, McManus, Schindler … Pollock &amp; Pinsky (13 authors) · Journal of Applied Ecology · 17 Nov 2026",
  body=[
   "An eco-evolutionary model simulated hypothetical MPA networks in the <b>Caribbean, Southwest Pacific and Coral Triangle</b> under an intermediate-emissions scenario (RCP 4.5). Every configuration raised regional coral cover compared with no MPAs, but none prevented an initial decline.",
   "The twist is in the larvae. Protecting <b>cooler reefs</b> (thermal refugia) mostly helped corals inside the network, but allowed or even worsened decline elsewhere as cold-adapted alleles spilled over. Protecting the <b>hottest reefs</b> mostly helped reefs <i>outside</i> the network by exporting warm-adapted larvae. A diverse portfolio landed in between. Existing networks are lopsided: reefs inside the Southwest Pacific and Coral Triangle MPAs are about <b>2 °C cooler</b> than those outside, while the Caribbean's are about <b>1 °C warmer</b>.",
  ],
  caveats="A simulation, and the benefits assume emissions cuts in line with RCP 4.5. The authors say plainly that MPA networks complement emissions reductions but can't replace them.",
  why="It's a network argument: larval connectivity is an interaction between reefs, and the value of protecting one depends on its place in the web. That framing carries straight over to species-interaction networks: a node's importance depends on what it exports.",
  arch=dict(realms=["Coral reef","Marine"], tasks=["Conservation planning"], study_type="Modelling", taxa=["Corals"], methods=["eco-evolutionary model","simulation"], topics=["marine protected areas","adaptive capacity","larval connectivity","thermal refugia"], relevance=3, found_by="B"),
  ref=[("doi:10.1111/1365-2664.70650","https://doi.org/10.1111/1365-2664.70650")]),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Coral reef","Marine"], study_type="Experimental", taxa=["Corals","Fish","Microbes"], methods=["field experiment","nutrient enrichment","consumer exclusion","microbiome sequencing"], topics=["marine heatwaves","recovery","Moorea","coral microbiome"], found_by="A"),
  label="Fish and nutrients decide which corals recover after back-to-back heatwaves (Sci Rep, 16 Nov).",
  text="Vompe … Vega Thurber ran a <b>five-year field experiment</b> in Moorea crossing nutrient enrichment with consumer exclusion around <i>Acropora retusa</i>, <i>Porites lobata</i> and <i>Pocillopora</i> colonies through two heatwaves. During the heat, local factors barely mattered. Afterwards they did, species by species: with fewer consumers, <i>A. retusa</i> and <i>P. lobata</i> died less at ambient nutrients, while under heavy consumer pressure <i>A. retusa</i> fared better with extra nutrients. Losing one <i>P. lobata</i> bacterial symbiont tracked mortality. [[doi:10.1038/s41598-026-70845-3|https://doi.org/10.1038/s41598-026-70845-3]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Coral reef","Marine","Deep sea"], modalities=["Video / imagery"], tasks=["Detection","Monitoring"], study_type="Methods / tool", taxa=["Corals"], methods=["YOLOv11","instance segmentation","Bland–Altman"], topics=["mesophotic reefs","ROV imagery","Red Sea"], found_by="B"),
  label="Segmenting deep corals from ROV video, with honest agreement stats (Ecol Inform, Nov).",
  text="Ezeta Watts … Benzoni annotated <b>2,055 frames</b> from 91 ROV and submersible transects in the Saudi Red Sea's mesophotic and rariphotic zones and trained four YOLOv11 models, one per coral group. Precision and recall ranged from 73% and 66% (zooxanthellate scleractinians) down to 52% and 46% (whip corals). Bland–Altman checks against human counts showed group- and depth-specific bias, including systematic undercounting for some groups. Reporting agreement, not just mAP: more of this, please. [[doi:10.1016/j.ecoinf.2026.104160|https://doi.org/10.1016/j.ecoinf.2026.104160]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Coral reef","Marine"], modalities=["Video / imagery"], tasks=["Monitoring"], study_type="Methods / tool", taxa=["Corals"], methods=["underwater image restoration","segmentation","benchmark"], topics=["coral bleaching","CoralWatch","image quality metrics"], found_by="B"),
  label="DigiWatch: score bleaching without the physical colour chart (Ecol Inform, Nov).",
  text="Elmezain … Hussain restore underwater images, segment the coral, then match its pixels straight to the digital CoralWatch palette. They benchmarked <b>16 dehazing models</b> on 3,400 expert-labelled 4K images; the best pipeline reached F1 0.780 and 92.65% accuracy, though the mean absolute error in bleaching percentage was still 20.57%. They also test which no-reference image-quality scores actually predict downstream performance. [[doi:10.1016/j.ecoinf.2026.104159|https://doi.org/10.1016/j.ecoinf.2026.104159]] · [[code|https://github.com/MahmoudElMezain/DigiWatch]]"),
]),
dict(title="Transferable CV/ML advances", sub="small model, few labels, smart picks", items=[
 dict(kind="main", tags=[("PEER REVIEWED",1),("EVALUATION",0)],
  head="Few-shot seafloor classification: a small frozen DINOv3 beats bigger backbones, and a linear SVM goes a long way",
  byline="Elkholy, Pizarro &amp; Ludvigsen · Frontiers in Marine Science · 20 Nov 2026",
  body=[
   "Annotation, not image collection, is now the bottleneck for benthic surveys, and labelled sets are small, patchy and imbalanced. The authors test a few-shot recipe: take a pretrained vision <b>foundation model</b>, freeze it, and fit a light classifier on a handful of labelled examples per class. They vary backbone family, model size, how the labelled “support set” is chosen and the adaptation algorithm, across three benthic image datasets.",
   "<b>DINOv3 ViT-S/16</b>, a small model, gave the strongest overall results, and <b>bigger backbones didn't consistently help</b>. A plain linear SVM was a strong, consistent adapter. Choosing support examples by clustering the embedding space beat class-balanced random picks on two datasets (average gains of 7.62 and 5.02 points, 95% CIs excluding zero) and was inconclusive on the third.",
  ],
  caveats="Those accuracy gains didn't consistently show up in macro-F1, so rare classes may not benefit. Three datasets, image-level classes rather than behaviour or interactions.",
  why="This is the cheapest strong baseline you can build for reef frames this term: no fine-tuning, a few labels per class, and a smarter way to choose which frames to label first. It's this week's explainer.",
  arch=dict(realms=["Marine","Coral reef"], modalities=["Video / imagery"], tasks=["Classification"], study_type="Evaluation", taxa=["Invertebrates","Corals"], methods=["DINOv3","few-shot learning","linear probe","foundation models","clustering-based sampling"], topics=["benthic imagery","annotation efficiency","label budget"], relevance=3, found_by="B"),
  ref=[("doi:10.3389/fmars.2026.1925773","https://doi.org/10.3389/fmars.2026.1925773")]),
]),
dict(title="Restoration and nature-based solutions", sub="a coral hug", items=[
 dict(kind="short", tags=[("PEER REVIEWED",1),("ICYMI",0)], arch=dict(realms=["Coral reef","Marine"], study_type="Experimental", taxa=["Corals"], methods=["aquarium experiment","symbiont density"], topics=["bleaching recovery","symbiont transfer","tissue fusion"], found_by="A"),
  label="ICYMI: bleached corals recover fast after touching a healthy clone-mate (Sci Adv, 14 Oct; NSF highlight 16 Nov).",
  text="Collins … Palumbi showed that a week of contact with healthy fragments (sometimes just 3 days) transferred enough symbionts to start sustained, full recovery, with symbiont doubling time of about 4 days by week one. The mechanism is <b>tissue fusion</b>, so it only works within the same genet; mixed-genet pairs turned antagonistic. Lab fragments so far, so field-scale use is untested. [[doi:10.1126/sciadv.aeh1580|https://doi.org/10.1126/sciadv.aeh1580]]"),
]),
dict(title="Wider field: big papers", sub="outside your lane, worth knowing", items=[
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Terrestrial"], study_type="Empirical / field", taxa=["Multiple taxa"], methods=["multidiversity","beta-diversity partitioning"], topics=["land-use intensification","cash-crop monocultures","homogenization","Indonesia"], found_by="AB"),
  label="Tropical monocultures reshuffle biodiversity rather than just flattening it (Nature, 18 Nov).",
  text="Guerrero-Ramírez … Kreft (47 authors) assessed <b>24 taxonomic groups and 40,049 species</b> from lowland forest to smallholder cash-crop monocultures in Indonesia. Monocultures lost about 78% of landscape and 50% of local multidiversity, yet showed no consistent homogenization: aboveground taxa shifted from turnover towards nestedness instead. [[doi:10.1038/s41586-026-11298-6|https://doi.org/10.1038/s41586-026-11298-6]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Terrestrial"], study_type="Empirical / field", taxa=["Mammals"], methods=["genomics","long-term health monitoring"], topics=["reintroduction","inbreeding","lethal recessive allele","Eurasian lynx"], found_by="B"),
  label="A reintroduction carried a lethal gene into Swiss lynx (Nat Ecol Evol, 13 Nov; this week's biggest buzz).",
  text="Niehaus … Pewsner traced lethal organ mineralization in young lynx to a recessive loss-of-function allele, brought in from one source population and amplified by founder effects and inbreeding. They call it the first causal variant for a lethal disease identified in a wild population. [[doi:10.1038/s41559-026-03204-0|https://doi.org/10.1038/s41559-026-03204-0]]"),
]),
dict(title="Weekly ML/CV explainer", sub="few-shot learning on frozen foundation models", items=[
 dict(kind="explainer", label="ML/CV 101 · FEW-SHOT CLASSIFICATION WITH FROZEN EMBEDDINGS", paras=[
  "<b>The idea.</b> A vision foundation model such as DINOv3 has already learned, from millions of images, to turn a picture into a list of numbers (an <b>embedding</b>) where similar-looking things sit close together. You don't retrain it. You <b>freeze</b> it, run your images through once, and keep the embeddings. Then you fit a very small model on top, often a linear classifier: a <b>linear probe</b>. With only a few labelled examples per class (the <b>support set</b>, “k-shot” means k per class), this works surprisingly well, because the hard part, seeing, was done in pre-training.",
  "<b>Why small can beat big.</b> Bigger backbones learn richer features, but one plausible reason they don't always win is that with five labels per class a simple classifier can't use all of them, and underwater images sit far from the web photos those models trained on. That's why Elkholy and colleagues (Transferable CV/ML, above) found ViT-S, the small one, did best overall and a linear SVM was a strong, consistent choice. <b>Which examples you label matters too:</b> clustering the embeddings and labelling representatives of each cluster covers the visual variety better than random picks, which is what gave their 5–8 point gains on two of three datasets.",
  "<b>Watch for:</b> how the support set was chosen, results for several values of k, and macro-F1 alongside accuracy (rare classes hide in averages). And split by site or video, or leakage will flatter you (see Critiques). <b>For your reef video:</b> embed frames or crops once with a frozen model, label a few clusters' worth of cleaning, chasing and nothing-happening, fit a probe, and see how far that gets you before you train anything bigger.",
 ]),
]),
dict(title="Datasets, tools and code", sub="better pictures, bitten leaves", items=[
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(item_type="paper", realms=["Terrestrial","Marine"], modalities=["Video / imagery"], tasks=["Monitoring","Behaviour classification"], study_type="Methods / tool", methods=["camera calibration","colour calibration","tracking","drones"], topics=["image acquisition","reproducibility","computer vision pipelines"], found_by="B"),
  label="An imaging primer for ecologists: get the pixels right before the AI (Methods Ecol Evol, 18 Nov).",
  text="Francisco … Koger &amp; Sridhar give practical guidelines on exposure, lighting, geometric and colour calibration and data management, with case studies on morphology from stills, multi-animal tracking and behaviour, and drone or satellite imagery. Open access, and worth an hour before your next field season. [[doi:10.1111/2041-210x.70448|https://doi.org/10.1111/2041-210x.70448]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1),("DATASET / BENCHMARK",0)], arch=dict(item_type="dataset", realms=["Terrestrial"], modalities=["Video / imagery"], tasks=["Classification"], study_type="Dataset", taxa=["Insects","Plants"], methods=["fine-grained visual classification","multi-task learning","domain adaptation"], topics=["herbivory","plant–insect interactions","bite marks"], found_by="B"),
  label="Identify the herbivore from its bite marks: a maize-leaf dataset (Sci Data, 21 Nov).",
  text="Qin … Zhang scanned <b>14,642 images</b> of maize leaves fed on by four caterpillar pests, each labelled with species, larval instar and age, with baselines for multi-task and cross-instar evaluation. Lab-reared and flatbed-scanned, so very controlled, but it's a rare benchmark where the label is an <i>interaction trace</i> rather than the animal. [[doi:10.1038/s41597-026-08441-3|https://doi.org/10.1038/s41597-026-08441-3]]"),
]),
dict(title="Critiques and nulls", sub="leakage, the sequel", items=[
 dict(kind="main", tags=[("PEER REVIEWED",1),("CRITIQUE / EVALUATION",0)],
  head="Bird-sound classifiers that learned the recordist: random splits inflated macro-F1 by up to 0.62",
  byline="Permana, Bintoro, Syahputra, Setiawan &amp; Rahman · Int J Research and Innovation in Applied Science · 17 Nov 2026",
  body=[
   "The benchmark: <b>3,023 Indonesian Xeno-canto recordings</b> (96 species, 126 recordists, 20,709 five-second windows), where the three biggest recordists supply 42% of the data. A CNN trained from scratch, an ImageNet-pretrained EfficientNet-B0 and a linear probe on <b>Perch 2.0</b> embeddings were scored under random-window, recording-grouped, recordist-grouped and temporal splits.",
   "Random windows made all three look near-perfect (macro-F1 0.972–0.979). Grouping by recordist separated them: <b>0.355, 0.492 and 0.760</b>. Even grouping by recording still inflated scores by 0.069–0.206, because the leak travels through shared site and session context. Removing or swapping the stationary noise floor cut the scratch CNN's inflation by 36–45%. Bioacoustic embeddings inflated least; ImageNet pre-training didn't help. So yes, a model can be a superb recordist detector and a mediocre bird detector.",
  ],
  caveats="A lower-profile journal, and I could read only the abstract. One region's citizen-science archive. The direction matches last week's Frey preprint and a lot of prior work.",
  why="For your reef video, the “recordist” is the camera, diver, site and day. Group your splits by those, and report both random and grouped scores so the gap is visible.",
  arch=dict(realms=["Terrestrial"], modalities=["Acoustics"], tasks=["Species detection"], study_type="Evaluation", taxa=["Birds"], methods=["grouped cross-validation","CNN","EfficientNet","Perch","linear probe"], topics=["data leakage","citizen-science archives","Xeno-canto"], relevance=3, found_by="B"),
  ref=[("doi:10.51584/ijrias.2026.11100113","https://doi.org/10.51584/ijrias.2026.11100113")]),
 dict(kind="short", tags=[("PEER REVIEWED",1),("REVIEW",0)], arch=dict(realms=["Marine","Freshwater"], modalities=["Multimodal","Video / imagery"], tasks=["Behaviour classification"], study_type="Review", taxa=["Fish"], methods=["multimodal deep learning","optical flow","calibration"], topics=["fish feeding assessment","aquaculture","feature–label coupling"], found_by="B"),
  label="When the label and the input are the same signal: a critical review of fish-feeding AI (Aquaculture J, 19 Nov).",
  text="Bhat, Sofi &amp; Huang appraise multimodal deep learning for fish feeding on label validity, data independence, robustness to sensor failure, calibration and deployment evidence. Their key worry is <b>feature–label coupling</b>: when labels are derived from motion and the model's inputs share the same optical-flow features, high accuracy may say little about the fish. They also note that uncertainty-aware training doesn't by itself make confidence calibrated. [[doi:10.3390/aquacj6040059|https://doi.org/10.3390/aquacj6040059]]"),
]),
dict(title="Policy and ocean news", sub="short pointers", items=[
 dict(kind="short", arch=dict(item_type="news", realms=["Marine"], topics=["COP31","ocean–climate","UNFCCC"], found_by="A"),
  label="COP31 ends without a cover decision, and the ocean text goes with it (22 Nov).",
  text="Talks in Antalya closed on Sunday after two days of overtime without agreement, so the draft cover decision, which Fiji says was the first to include ocean provisions, fell. A Fiji-led push to save the ocean language as a standalone decision was blocked; it now waits for next year. The presidency's non-binding Antalya Ocean and Seas Compact (16 Nov) stands, inviting work through regional seas arrangements without new obligations. [[UN News|https://news.un.org/en/story/2026/11/1168855]] · [[Ocean Conservancy|https://oceanconservancy.org/newsroom/press-release/2026/11/22/cop31-delivers-devastating-setback-to-ocean-climate-action/]] · [[Compact text|https://cop31.tr/news-detail/antalya-ocean-and-seas-compact]]"),
]),
dict(title="Conferences, workshops, events and training", sub="dates checked 23 Nov", items=[
 dict(kind="short", arch=dict(item_type="event", realms=["Terrestrial","Marine"], modalities=["Acoustics"], topics=["IBAC","bioacoustics conference","South Africa"], found_by="A"),
  label="IBAC 2027 in Kruger National Park, 26 Sep–1 Oct 2027: abstracts open, free to submit.",
  text="The 30th International Bioacoustics Congress comes to Africa for the first time, hosted by the African Bioacoustics Community at Skukuza. Standard talks, 5-minute speed talks and posters; the home page gives an abstract deadline of 1 May 2027 (the abstract page says 2026, presumably a typo), and standard registration runs to 30 Jun 2027. [[ibac2027.com|https://www.ibac2027.com/]]"),
 dict(kind="short", arch=dict(item_type="event", topics=["ASAB","animal behaviour","postgraduate conference"], found_by="A"),
  label="ASAB Spring 2027, University of Portsmouth, 7–9 Apr 2027.",
  text="The traditionally postgraduate- and early-career-focused behaviour meeting, with career training. Abstract and registration dates are still “TBC”, so bookmark it. [[asab.org|https://www.asab.org/conferences-events/2027/4/7/asab-spring-2027]]"),
]),
dict(title="Funding radar", sub="for a QMUL 2nd-year PhD", items=[
 dict(kind="short", arch=dict(item_type="funding", topics=["ASAB","conference attendance grant"], found_by="A"),
  label="ASAB conference attendance grants of up to £750: deadline 1 Feb 2027.",
  text="Listed for ASAB Spring 2027 (the 1 Dec round is for grants over £750, open only to applicants from developing countries). Childcare and accessibility grants are also offered. Check eligibility on the ASAB site. [[asab.org|https://www.asab.org/conferences-events/2027/4/7/asab-spring-2027]]"),
 dict(kind="short", arch=dict(item_type="funding", topics=["Leverhulme","early career fellowship","planning"], found_by="A"),
  label="One for later: Leverhulme Early Career Fellowships (current round closes 18 Feb 2027).",
  text="Three years; the Trust pays 100% of salary up to £56,000 in year one and 50% (up to £28,000) in years two and three, plus up to £6,000 a year for research costs. You must have submitted your thesis by the closing date, so this round is too early for you, but it's a good one to plan your post-PhD timing around. [[leverhulme.ac.uk|https://www.leverhulme.ac.uk/early-career-fellowships]]"),
]),
dict(title="Catch-up", sub="five must-reads you may have missed 🧭", items=[
 dict(kind="main", tags=[("PEER REVIEWED",1),("2022",0),("METHODS / TOOL",0),("POSE &amp; TRACKING",0)],
  head="Multi-animal pose estimation, identification and tracking with DeepLabCut",
  byline="Lauer, Zhou, Ye, Menegas, Schneider, Nath … Mathis &amp; Mathis (15 authors) · Nature Methods · 2022",
  body=["Single-animal pose estimation had become routine; groups were another matter, because <b>interactions cause occlusions</b> and similar-looking animals get very close. This paper extended DeepLabCut, a widely used open-source pose toolbox, with <b>animal assembly and tracking</b> for multi-animal scenes, plus the option to <b>predict identity</b> to keep tracks right through occlusions. Four benchmark datasets of varying difficulty were released with it.",
        "Why it mattered: it made multi-animal keypoints a routine, open workflow, which is the input most interaction classifiers (including last week's MICE) now assume."],
  caveats="You still need labelled frames for each new set-up, and lab datasets dominate. Murky water and partial views on reefs are harder.",
  why="Before you can classify a cleaning bout you need to know which fish is which, frame after frame. This is the reference for doing that with keypoints.",
  extra=[("SINCE THEN","Ye et al. (2024) released SuperAnimal, pretrained pose foundation models covering over 45 species that work without new labels and are 10–100× more data-efficient when fine-tuned. [[doi:10.1038/s41467-024-48792-2|https://doi.org/10.1038/s41467-024-48792-2]]"),
         ("READING LEVEL","Read the methods"),
         ("CODE/DATA","[[DeepLabCut on GitHub|https://github.com/DeepLabCut/DeepLabCut]]")],
  arch=dict(interest_area="Behaviour classification, pose and tracking", realms=["Terrestrial","Freshwater"], modalities=["Video / imagery"], tasks=["Behaviour classification","Tracking"], study_type="Methods / tool", taxa=["Mammals","Fish"], methods=["pose estimation","multi-animal tracking","identity prediction"], topics=["DeepLabCut","occlusion","benchmarks"]),
  ref=[("Nature Methods, 2022 · doi:10.1038/s41592-022-01443-0","https://doi.org/10.1038/s41592-022-01443-0")]),
 dict(kind="main", tags=[("PEER REVIEWED",1),("2021",0),("METHODS / TOOL",0),("POLLINATION CV",0)],
  head="Tracking individual honeybees among wildflower clusters with computer vision-facilitated pollinator monitoring",
  byline="Ratnayake, Dyer &amp; Dorin · PLOS ONE · 2021",
  body=["Tracking unmarked insects outdoors is hard: wind-blown foliage, 3D plant structure, and animals vanishing under leaves. The authors combined <b>background subtraction with deep-learning detection</b> in a hybrid tracker that notices when a bee is occluded, when it re-emerges and when it leaves the frame, then stitches the positions into trajectories. It tracked honeybees at a rate of <b>86.6%</b>, 43% higher than the standalone (and computationally heavier) YOLOv2 detector.",
        "Why it mattered: it showed that a cheap hybrid of classic and deep methods can turn field video into flower-visit data, the raw material of plant–pollinator networks."],
  caveats="One species, one site type, and the comparison was with an older detector. Detection models have improved a lot since.",
  why="Swap “bee among flowers” for “cleaner among clients”: the same occlusion-aware tracking logic is what turns reef video into interaction events.",
  extra=[("SINCE THEN","The same group extended it to tracking multiple insect species for precision pollination (Ratnayake et al., Int J Computer Vision 2023). [[doi:10.1007/s11263-022-01715-4|https://doi.org/10.1007/s11263-022-01715-4]]"),
         ("READING LEVEL","Read the methods"),
         ("CODE/DATA","[[Polytrack (the group's later multi-species tracker)|https://github.com/malikaratnayake/Polytrack]]")],
  arch=dict(interest_area="CV/ML for species interactions: pollination", realms=["Terrestrial"], modalities=["Video / imagery"], tasks=["Interaction classification","Tracking"], study_type="Methods / tool", taxa=["Insects","Plants"], methods=["background subtraction","YOLO","hybrid tracking"], topics=["pollinator monitoring","flower visits","occlusion"]),
  ref=[("PLOS ONE, 2021 · doi:10.1371/journal.pone.0239504","https://doi.org/10.1371/journal.pone.0239504")]),
 dict(kind="main", tags=[("PEER REVIEWED",1),("2017",0),("FIELD STUDY",0),("CORAL BLEACHING",0)],
  head="Global warming and recurrent mass bleaching of corals",
  byline="Hughes, Kerry, Álvarez-Noriega, Álvarez-Romero, Anderson, Baird … Wilson (46 authors) · Nature · 2017",
  body=["Using aerial and underwater surveys of Australian reefs plus satellite sea temperatures, the authors showed that the footprints of the Great Barrier Reef's 1998, 2002 and 2016 bleaching events were set by each year's pattern of heat. The 2016 event was the most severe, affecting <b>91% of individual reefs</b>. <b>Water quality and fishing pressure had minimal effect</b> on 2016 bleaching, and past bleaching in 1998 and 2002 didn't lessen it.",
        "Why it mattered: it was the clearest evidence that local protection buys reefs little resistance to extreme heat, and it reset reef conservation around climate action."],
  caveats="Bleaching is not mortality, and it's one (huge) reef system. Local management still matters for recovery, which is exactly what this week's Moorea paper tests.",
  why="It's the baseline story behind your first chapter's reefs: why recovery, restoration and monitoring at scale became urgent.",
  extra=[("SINCE THEN","Hughes et al. (2018) followed the 2016 heatwave: fast-growing staghorn and tabular corals suffered a catastrophic die-off that transformed 29% of the reef's 3,863 reefs. [[doi:10.1038/s41586-018-0041-2|https://doi.org/10.1038/s41586-018-0041-2]]"),
         ("READING LEVEL","Read the methods")],
  arch=dict(interest_area="Coral reef ecology and conservation: bleaching", realms=["Coral reef","Marine"], modalities=["Remote sensing"], tasks=["Monitoring"], study_type="Empirical / field", taxa=["Corals"], methods=["aerial surveys","degree heating weeks","underwater surveys"], topics=["mass bleaching","Great Barrier Reef","local protection"]),
  ref=[("Nature, 2017 · doi:10.1038/nature21707","https://doi.org/10.1038/nature21707")]),
 dict(kind="main", tags=[("PEER REVIEWED",1),("2017",0),("REVIEW",0),("CLIMATE IMPACTS",0)],
  head="Biodiversity redistribution under climate change: Impacts on ecosystems and human well-being",
  byline="Pecl, Araújo, Bell, Blanchard, Bonebrake, Chen … Williams (41 authors) · Science · 2017",
  body=["A landmark review of how climate change is moving plants and animals around the planet, and why that matters beyond ecology. Shifting ranges create <b>new communities and ecosystems</b>, and those changes feed back on <b>human well-being</b> and society. The authors assess what this means for the Sustainable Development Goals.",
        "Why it mattered: it put species redistribution on the policy map as a human problem, not just a biogeography one."],
  caveats="A broad review, so it's a map of the problem rather than new data.",
  why="Range shifts make brand-new species pairs meet. Novel interactions are exactly what an automated interaction classifier should be ready to catch.",
  extra=[("SINCE THEN","Lenoir et al. (2020) synthesised range shifts worldwide and found species track warming more closely in the oceans than on land. [[doi:10.1038/s41559-020-1198-2|https://doi.org/10.1038/s41559-020-1198-2]]"),
         ("READING LEVEL","Worth a full read")],
  arch=dict(interest_area="Climate change and human impacts, ecosystem services", realms=["Marine","Terrestrial","Freshwater"], study_type="Review", taxa=["Multiple taxa"], methods=["synthesis"], topics=["range shifts","novel communities","human well-being","SDGs"]),
  ref=[("Science, 2017 · doi:10.1126/science.aai9214","https://doi.org/10.1126/science.aai9214")]),
 dict(kind="main", tags=[("PEER REVIEWED",1),("2020",0),("REVIEW",0),("NbS",0)],
  head="Understanding the value and limits of nature-based solutions to climate change and other global challenges",
  byline="Seddon, Chausson, Berry, Girardin, Smith &amp; Turner · Philosophical Transactions of the Royal Society B · 2020",
  body=["Nature-based solutions are pitched as a win for climate, biodiversity and people, but their benefits hadn't been rigorously assessed. This review weighs that promise: concerns about reliability and cost-effectiveness versus engineered options, resilience to climate change itself, and trade-offs such as <b>afforestation with non-native monocultures</b> that store carbon but harm biodiversity. It also lays out the financial and governance barriers to doing NbS at scale.",
        "Why it mattered: it became the go-to reference for separating good NbS from greenwash."],
  caveats="Mostly land-focused; ocean and reef NbS get less space.",
  why="Coral restoration is often sold as an NbS. This gives you the vocabulary to ask whether a reef project delivers for biodiversity <i>and</i> people.",
  extra=[("SINCE THEN","Seddon et al. (2021) distilled it into four guiding principles, starting with: NbS are not a substitute for rapidly phasing out fossil fuels, and they span ecosystems on land and in the sea, not just forests. [[doi:10.1111/gcb.15513|https://doi.org/10.1111/gcb.15513]]"),
         ("READING LEVEL","Skim the abstract")],
  arch=dict(interest_area="Restoration and nature-based solutions", realms=["Terrestrial","Marine"], study_type="Review", methods=["synthesis"], topics=["nature-based solutions","climate adaptation","afforestation","governance"]),
  ref=[("Phil Trans R Soc B, 2020 · doi:10.1098/rstb.2019.0120","https://doi.org/10.1098/rstb.2019.0120")]),
]),
]
SIGNOFF_TITLE = "Back to the surface 🌊"
SIGNOFF = signoff_lines(first_issue=False)
DISCLAIMER = "Summaries draw on abstracts and publisher, preprint or organiser pages (accessed 23 Nov 2026). Preprints aren't peer reviewed. Funding and event details can change: confirm with the organiser and your research office, and check sources before citing."
IMPRINT = "Literature Deep Dive · made for A. du Luart · Issue 005 · 23 Nov 2026"
