# -*- coding: utf-8 -*-
# Literature Deep Dive ISSUE 006 (23-29 Nov 2026). Links: [[text|url]].
# Every item checked on 30 Nov 2026 against Crossref / OpenAlex / bioRxiv / arXiv / publisher or organiser page (research/meta.json); numbers come from abstracts or source pages only.
import sys; sys.path.insert(1, '/workspace/amy-digest/buildtools')
from config import view_url
from house_style import signoff_lines
NUM = "006"
SUBJECT = "Literature Deep Dive #6: missed bees, fearful rabbitfish and ancient mutualist networks"
TITLE = "Literature Deep Dive"
KICKER = "ISSUE 006 · 30 NOV 2026"
GREETING = "Hi Mermaid Queen! 🐠"
TAGLINE = "your weekly dip into reef science, interactions & AI 🐚💗"
VIEW_URL = view_url(NUM)
TOPRIGHT = "Issue 006 · 23–29 Nov"
PREHEADER = "Annotators missed almost half the bees, rabbitfish that won't graze far from shelter, mutualist networks that kept their shape for millions of years, segmentation from a single example, and five Catch-up must-reads from nestedness to BioCLIP."
D = "/workspace/amy-digest/issue-006/"
OUT_COMPACT = D + "issue-006-compact.html"
OUT_FULL = D + "issue-006.html"
OUT_TXT = D + "issue-006.txt"

INTRO = [
 "Issue six covers 23–29 Nov 2026. Every item was checked against its DOI, preprint server or organiser page, and I've said where I could only read the abstract.",
 "The theme, more or less: <b>who meets whom, and who gets counted</b>. The headline act is a pollinator-detection study where careful humans <i>missed 46.5% of the bees</i> until an AI-assisted loop found them. Then rabbitfish that refuse to graze far from shelter (a seascape of fear, mapped with LiDAR and drones), and a Nat Ecol Evol method that reconstructs ancestral interaction networks and finds mutualist modules that have held their shape for millions of years.",
 "Also: a frozen-feature behaviour toolkit, a training-free baseline that quietly matches fancy self-supervised encoders (ouch), genetic change in GBR corals after mass bleaching, eDNA that sees the bleaching too, and this week's explainer on promptable and in-context segmentation.",
 "Deadline alert: the SEB travel grant round (up to £800) closes Thu 31 Dec, and DCLDE 2027 abstracts are due 14 Feb.",
]
KEY_PILLS = [("PREPRINT", "not peer reviewed"), ("PEER REVIEWED", "journal published"), ("ICYMI", "older than this week")]

SECTIONS = [
dict(title="The headline act", sub="the bees we miss, and the fish that stay home", items=[
 dict(kind="main", tags=[("PEER REVIEWED",1),("METHODS / EVALUATION",0)],
  head="AI-assisted annotation finds the pollinators humans missed, and the detector gets much better for it",
  byline="Chong, Vercher Prats, Nachtweide, Bauer … Mayr (13 authors) · Ecological Informatics · online 26 Nov 2026",
  body=[
   "Pollinator–flower visits are one of the most automatable species interactions, but only if your training labels are complete. Honeybees and bumblebees are tiny against busy crop backgrounds, so even careful annotators miss them, and every missed bee is taught to the model as “background”. The authors built an <b>AI-assisted annotation loop</b>: a detector proposes boxes, humans check and correct them, and the cleaner labels train the next detector.",
   "Plain manual annotation would have <b>missed 46.5% of the final annotations</b>. As the number of annotated pollinators grew, the detector improved by <b>28.7, 25.6 and 24.0 percentage points</b> in mAP, precision and recall. The dataset spans several agricultural treatments, and the model looked able to transfer to new treatments as long as data collection and target categories stayed consistent.",
  ],
  caveats="I could read only the abstract (Elsevier full text). Two bee groups in crop fields; the abstract doesn't say how the model handles flower <i>visits</i> versus bees merely in frame, or how annotators were split from evaluation.",
  why="Your reef video has the same problem in a different costume: small cleaner wrasse, partial views, and an annotator who blinks. Before blaming the model, audit your labels. A propose-then-correct loop is cheap and turns your detector into a second pair of eyes for the dataset itself.",
  arch=dict(realms=["Terrestrial"], modalities=["Video / imagery"], tasks=["Detection","Interaction classification"], study_type="Methods / tool", taxa=["Insects","Plants"], methods=["object detection","AI-assisted annotation","human-in-the-loop"], topics=["pollinator monitoring","label completeness","small objects","agriculture"], relevance=3, found_by="B"),
  ref=[("doi:10.1016/j.ecoinf.2026.104172","https://doi.org/10.1016/j.ecoinf.2026.104172")]),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Marine"], modalities=["Remote sensing","Multimodal"], tasks=["Interaction inference","Monitoring"], study_type="Empirical / field", taxa=["Fish","Algae"], methods=["LiDAR","drone mapping","visual surveys","translocation experiments"], topics=["herbivory","landscape of fear","invasive rabbitfish","Mediterranean marine forests"], found_by="B"),
  label="Rabbitfish won't graze far from shelter, so seaweed forests survive on flat reef (Mar Environ Res, 24 Nov).",
  text="Ohayon … Rilov combined <b>LiDAR and drone mapping</b>, visual surveys, grazing scores and macroalgal translocations at Bat Galim reef, Israel. Complex reef held lots of invasive rabbitfish and turf; flat platforms nearby kept dense <i>Gongolaria</i> and <i>Sargassum</i> forests. Distance from complex reef explained <b>61% of the deviance</b> in grazing status (local roughness: 11.8%), grazing stopped about 19–32 m from reef edges, and translocated algae vanished within 6 h on complex reef but survived on the flats. A herbivory interaction you can literally see from the air. [[doi:10.1016/j.marenvres.2026.108580|https://doi.org/10.1016/j.marenvres.2026.108580]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1),("PERSPECTIVE",0)], arch=dict(realms=["Marine","Freshwater","Aerial"], modalities=["Video / imagery"], tasks=["Interaction inference","Behaviour classification"], study_type="Perspective", taxa=["Fish","Birds","Insects"], methods=["collective behaviour"], topics=["predator–prey","collective motion","deception","starling murmurations"], found_by="A"),
  label="Waves through schools and flocks may be built to fool predators (Science Perspective, 26 Nov).",
  text="Sampaio &amp; Couzin pull together starling bands, diving waves in sulphur molly shoals that delay bird attacks, and shimmering giant honeybees. In each, the pattern travels faster than the animals making it. They argue these displays may have evolved to mislead predator vision, and suggest experiments that change wave timing while holding group size and density fixed. A perspective, not new data, but it's a reminder that an “interaction” can be a group-level event, not one fish touching another. [[doi:10.1126/science.aek0041|https://doi.org/10.1126/science.aek0041]] · [[MPI-AB summary|https://phys.org/news/2026-11-displays-animal-groups-evolved-predators.html]]"),
]),
dict(title="Multimodal AI and interaction networks", sub="networks with a very long memory", items=[
 dict(kind="main", tags=[("PEER REVIEWED",1),("METHODS / TOOL",0)],
  head="ELEFANT reconstructs ancestral interaction networks, and mutualist modules turn out to be ancient",
  byline="Perez-Lamarque, Andréoletti, Morillon, Pion-Piola, Lambert &amp; Morlon · Nature Ecology &amp; Evolution · 27 Nov 2026",
  body=[
   "Interaction networks are usually snapshots. This paper asks what they looked like in the deep past. <b>ELEFANT</b> assumes who-interacts-with-whom is shaped by unobserved traits that evolve along phylogenies, so present-day phylogenies plus present-day interaction data can be used to reconstruct <b>ancestral networks</b>. Simulations showed the reconstructions are reliable.",
   "They applied it to plant mutualisms with <b>arbuscular mycorrhizal fungi</b> (global), <b>bat pollinators</b> (Neotropics) and <b>bird seed dispersers</b>. All three networks have a <b>modular structure that seems to have persisted for millions of years</b>, partly because interactions are evolutionarily conserved: as species diversify, they rarely switch partners.",
  ],
  caveats="Inference rests on a trait-evolution model and on today's sampled interactions, so gaps in present-day networks propagate backwards. Modules are deep-time and continental, far from the reef-patch scale.",
  why="If partners are phylogenetically conserved, phylogeny is a useful prior for your classifiers and for filling unobserved edges: a cleaner's relatives probably clean similar clients. ELEFANT's code and data are open (GitHub + OSF).",
  arch=dict(realms=["Terrestrial"], tasks=["Network construction","Interaction inference"], study_type="Methods / tool", taxa=["Plants","Fungi","Mammals","Birds"], methods=["ancestral reconstruction","phylogenetic comparative methods","latent traits"], topics=["mutualistic networks","modularity","macroevolution","pollination","seed dispersal"], relevance=2, found_by="AB"),
  ref=[("doi:10.1038/s41559-026-03235-7","https://doi.org/10.1038/s41559-026-03235-7"),("ELEFANT code","https://github.com/BPerezLamarque/ELEFANT")]),
]),
dict(title="Bioacoustics and PAM", sub="frogs, embeddings and a damselfish that can't tell", items=[
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Terrestrial","Freshwater"], modalities=["Acoustics"], tasks=["Species detection","Monitoring"], study_type="Empirical / field", taxa=["Amphibians"], methods=["BirdNET embeddings","observer surveys","cost comparison"], topics=["frog monitoring","PAM vs observers","Australia"], found_by="B"),
  label="Recorders beat people for frogs in the long run, with BirdNET embeddings doing the sorting (Ecography, 28 Nov).",
  text="Hoefer … Schwarzkopf analysed <b>over 300,000 hours</b> of audio from six eucalypt woodland sites using BirdNET embeddings and found 34 frog species. Observers won over short 28-day windows (they can see frogs too), but long-term PAM found <b>48% more species</b> and cost about <b>five times less</b>. They recommend a hybrid: short targeted surveys plus long-term recorders. Note the tool: a <i>bird</i> model's embeddings, reused for frogs. [[doi:10.1002/ecog.08717|https://doi.org/10.1002/ecog.08717]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Coral reef","Marine"], modalities=["Acoustics"], tasks=["Behaviour classification"], study_type="Experimental", taxa=["Fish"], methods=["field playback"], topics=["courtship sounds","species recognition","damselfish","Moorea"], found_by="B"),
  label="A reef damselfish courts to any Dascyllus sound, so species recognition must be multimodal (Anim Behav, 25 Nov).",
  text="Laboury, Aubin, Lecchini &amp; Parmentier played courtship sounds to wild male threespot dascyllus in the Moorea lagoon. Playback boosted courtship (signal jumps, sounds, colour changes), but males didn't discriminate their own species' sounds from other <i>Dascyllus</i>, and only sound duration mattered (longer sounds, stronger response). The authors suggest species recognition relies on visual cues too. Sound alone isn't the whole message: a nice argument for pairing hydrophones with cameras. [[doi:10.1016/j.anbehav.2026.123786|https://doi.org/10.1016/j.anbehav.2026.123786]]"),
]),
dict(title="Coral reef ecology and conservation", sub="genes, heat and a decade of loss", items=[
 dict(kind="main", tags=[("PEER REVIEWED",1),("GENOMICS",0)],
  head="Sixteen years of coral genotypes show gene pools shifting after mass bleaching",
  byline="Quigley &amp; Matz · Science Advances · 25 Nov 2026",
  body=[
   "Can corals evolve fast enough to matter? The authors assembled <b>16 years of genetic data (2003–2019, N = 903)</b> from two Great Barrier Reef corals, spanning mass mortality events. In <i>Acropora tenuis</i> they found polygenic signals of evolution, with larger genetic shifts after bleaching than at other times; <i>A. millepora</i> showed a similar but non-significant trend.",
   "A <b>random forest</b> picked out the post-bleaching shifts and three variants driving its splits, and critical transitions in <b>34 years of satellite thermal data</b> lined up with them. Genome-wide covariance in allele frequencies points to selection rather than drift: measurable evolution on sub-decadal timescales.",
  ],
  caveats="One significant species of two, and the authors themselves “caution against overoptimism”: adaptation this fast still needs emissions cut urgently.",
  why="It's the evolutionary backdrop for your restoration and monitoring chapters: the reef you film after a heatwave may be genetically different from the one before, not just emptier.",
  arch=dict(realms=["Coral reef","Marine"], modalities=["Remote sensing"], tasks=["Monitoring"], study_type="Empirical / field", taxa=["Corals"], methods=["population genomics","random forest","time series"], topics=["rapid adaptation","mass bleaching","Great Barrier Reef","selection"], relevance=2, found_by="B"),
  ref=[("doi:10.1126/sciadv.aeh7301","https://doi.org/10.1126/sciadv.aeh7301")]),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Coral reef","Marine"], tasks=["Monitoring"], study_type="Empirical / field", taxa=["Corals"], methods=["long-term monitoring","temperature loggers","benthic surveys"], topics=["marine heatwaves","thermal variability","coral disease","Heron Island"], found_by="B"),
  label="Thermally variable reef habitats lost the most coral in 2024 (Ecology, 24 Nov).",
  text="Brown … Barott tracked eight Heron Island sites for a decade (2015–2024), with daily swings of 2.4–7.7 °C. About half the hard coral was lost overall. Despite similar heat stress, live coral fell <b>66–82%</b> on the reef flat and deep lagoon versus 35–39% on the slope, and disease and growth anomalies appeared for the first time after 2024. So a lifetime of variable temperatures didn't protect corals in an extreme heatwave. [[doi:10.1002/ecy.70586|https://doi.org/10.1002/ecy.70586]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Coral reef","Marine"], tasks=["Monitoring"], study_type="Empirical / field", taxa=["Corals"], methods=["functional traits","long-term surveys"], topics=["functional richness","marine heatwaves","Persian/Arabian Gulf"], found_by="AB"),
  label="The world's hottest reefs lost about half their functional richness (Sci Rep, 26 Nov).",
  text="Zinman … Bauman applied a response-effect trait framework to <b>16 years</b> of Gulf coral surveys. Recurrent heatwaves cut functional richness by roughly 50% and shifted communities towards tolerant but less structurally complex growth forms. The Gulf already lives at temperatures projected elsewhere for 2100, so this is a preview. [[doi:10.1038/s41598-026-81704-6|https://doi.org/10.1038/s41598-026-81704-6]]"),
 dict(kind="short", tags=[("PREPRINT",0)], arch=dict(item_type="preprint", realms=["Coral reef","Marine"], modalities=["eDNA"], tasks=["Monitoring"], study_type="Methods / tool", taxa=["Corals"], methods=["eDNA metabarcoding","photo transects"], topics=["mass bleaching","Rowley Shoals","monitoring at scale"], found_by="B"),
  label="Seawater eDNA tracks coral community change after bleaching (bioRxiv, 26 Nov).",
  text="Thomas … Gilmour sampled Mermaid Reef (Rowley Shoals) before and after the 2025 heatwave. Photo transects showed <i>Acropora</i> collapsing; eDNA did too, and reads matched photo-transect cover with strongly aligned multivariate patterns. A promising scale-up for remote reefs, still a preprint. [[doi:10.64898/2026.11.24.769030|https://doi.org/10.64898/2026.11.24.769030]]"),
]),
dict(title="Behaviour classification", sub="frozen features and wolves in packs", items=[
 dict(kind="short", tags=[("PREPRINT",0),("METHODS / TOOL",0)], arch=dict(item_type="preprint", modalities=["Video / imagery"], tasks=["Behaviour classification","Segmentation"], study_type="Methods / tool", methods=["SAM 3","DINOv3","pose embeddings","unsupervised discovery","YOLO distillation"], topics=["species-agnostic behaviour analysis","foundation models","no pose labels"], found_by="AB"),
  label="Detail: behaviour analysis from foundation-model embeddings, no pose labels needed (bioRxiv, 25 Nov).",
  text="Lurbur, Iyer, Just, Coffey &amp; Golden segment animals with <b>SAM 3</b>, align them with keypoints found by DINOv3 patch matching, and encode each frame with a frozen <b>DINOv3</b> into a “pose embedding”. Beyond a few annotated example frames, no labelled training data are needed; modules do unsupervised behaviour discovery, example-based retrieval and precision auditing, and the models can be distilled into YOLO for a single consumer GPU. Built mostly for lab set-ups, but open source and species-agnostic by design. [[doi:10.64898/2026.11.24.769032|https://doi.org/10.64898/2026.11.24.769032]] · [[code|https://github.com/detail-embedding/detail]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Terrestrial"], modalities=["Video / imagery"], tasks=["Monitoring","Detection"], study_type="Empirical / field", taxa=["Mammals"], methods=["camera traps","spatial clustering","spatial capture-recapture"], topics=["wolf recolonisation","group detections","density dependence","Swiss Alps"], found_by="B"),
  label="Counting wolf packs without identifying a single wolf (Ecol Appl, 23 Nov).",
  text="Verschueren, Braunisch, Debons &amp; Arlettaz ran winter camera traps at <b>102 sites</b> (2015–2023), clustered <i>group</i> detections into putative packs and used packs as units in spatial capture-recapture: <b>10 packs</b>, about 0.4 per 100 km², and growth shifting from exponential to density-dependent a year before Swiss culling began. Social units as the thing you detect is a handy idea for any group-living species. [[doi:10.1002/eap.70371|https://doi.org/10.1002/eap.70371]]"),
]),
dict(title="Transferable CV/ML advances", sub="segment it like this one", items=[
 dict(kind="short", tags=[("PREPRINT",0)], arch=dict(title="Segment Anything In-Context via Visual Demonstrations", item_type="preprint", modalities=["Video / imagery"], tasks=["Segmentation"], study_type="Methods / tool", methods=["in-context segmentation","foundation models","visual prompts"], topics=["out-of-domain generalisation","scientific imagery"], found_by="B"),
  label="SAYD: show it one masked example and it segments the same kind of thing elsewhere (arXiv, 23 Nov).",
  text="Wang, Duan, Ye &amp; Kong trained an in-context segmentation model on 12 public panoptic datasets. Give it prompt images with masks, and it finds matching regions in a new image, including concepts that are hard to put into words. They report it significantly outperforms in-context and open-vocabulary methods across <b>24 out-of-domain benchmarks</b>, including biological and ecological imagery. Their own caveat: a clear gap remains on scientific images. This week's explainer. [[arXiv:2611.29896|https://arxiv.org/abs/2611.29896]] · [[code|https://github.com/WangYZ1608/SAYD]]"),
]),
dict(title="Restoration and nature-based solutions", sub="symbiont starter packs and hungry urchins", items=[
 dict(kind="short", tags=[("PREPRINT",0)], arch=dict(item_type="preprint", realms=["Coral reef","Marine"], study_type="Experimental", taxa=["Corals","Microbes"], methods=["symbiont inoculation","field deployment"], topics=["coral recruits","Symbiodiniaceae","restoration"], found_by="AB"),
  label="Giving coral recruits cultured symbionts before deployment roughly doubles survival (bioRxiv, 24 Nov).",
  text="Pfeffer … Abdul Wahab inoculated sexually propagated <i>Acropora spathulata</i> recruits with cultured <i>Cladocopium</i> (C1) or <i>Durusdinium trenchii</i> (D1) and deployed them on the central GBR. Both treatments about <b>doubled survival</b> versus controls, though the benefit varied with habitat, so timing of symbiont uptake seemed to matter more than which genus. [[doi:10.64898/2026.11.14.766699|https://doi.org/10.64898/2026.11.14.766699]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Marine"], study_type="Experimental", taxa=["Algae","Invertebrates"], methods=["grazer exclusion","green gravel outplants"], topics=["kelp restoration","urchin barrens","herbivory","British Columbia"], found_by="AB"),
  label="Urchins and snails cap kelp restoration, and small cages don't fix it (Mar Biol, 26 Nov).",
  text="Rehill, Dykman, Schuster &amp; Baum outplanted giant kelp on small and large green gravel at six Barkley Sound sites. Fewer urchins and red turban snails meant better kelp survival and growth, and exclusion devices helped, but survival stayed low overall (bigger gravel did better). The interaction sets the ceiling: restoration here needs broader grazer management. [[doi:10.1007/s00227-026-04977-5|https://doi.org/10.1007/s00227-026-04977-5]]"),
]),
dict(title="Wider field: big papers", sub="outside your lane, worth knowing", items=[
 dict(kind="short", tags=[("PEER REVIEWED",1)], arch=dict(realms=["Terrestrial"], modalities=["Remote sensing"], study_type="Empirical / field", taxa=["Plants"], methods=["satellite resilience metrics","machine learning","CMIP6 projections"], topics=["tree diversity","forest resilience","climate change"], found_by="B"),
  label="Tree diversity steadies forests in some places and not others (Nat Ecol Evol, 27 Nov).",
  text="Hong … Chen paired richness from <b>over 0.7 million forest plots</b> with satellite resilience metrics. Diversity went with higher resilience in 51.5% of forests (especially arid) but lower in 48.5% (mainly moist), driven by climatic stress, and future climate shifts these effects. Not universal, not static. [[doi:10.1038/s41559-026-03254-4|https://doi.org/10.1038/s41559-026-03254-4]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1),("ICYMI",0)], arch=dict(realms=["Marine"], tasks=["Interaction inference"], study_type="Modelling", taxa=["Fish","Marine mammals","Birds"], methods=["end-to-end ecosystem model"], topics=["predator culls","salmon recovery","indirect effects","food webs"], found_by="A"),
  label="ICYMI: culling seals and seabirds probably wouldn't help salmon (Science, 19 Nov).",
  text="Gomes, Crozier, Ruzicka, Huff &amp; Stewart used an end-to-end ecosystem model to test widespread predator culls. Indirect food-web effects and the low biomass of top predators mean culls are unlikely to benefit salmon; more abundant fish predators, northward-expanding competitors and temperature-sensitive prey matter more. Food webs bite back. [[doi:10.1126/science.aeb1122|https://doi.org/10.1126/science.aeb1122]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1),("REVIEW",0)], arch=dict(realms=["Terrestrial","Marine"], modalities=["Remote sensing"], study_type="Review", methods=["drones","photogrammetry","physiological validation"], topics=["body condition","wildlife health","remote assessment"], found_by="AB"),
  label="Measuring wildlife condition from drones needs physiology to back it (Science Review, 26 Nov).",
  text="Shero … Bierlich (7 authors) review traditional and remote ways to assess body condition, stressing lipid <i>and</i> lean mass, and offer a framework matching each method to the resolution, species and scale needed, with better research ethics. [[doi:10.1126/science.aed3374|https://doi.org/10.1126/science.aed3374]]"),
]),
dict(title="Weekly ML/CV explainer", sub="promptable and in-context segmentation", items=[
 dict(kind="explainer", label="ML/CV 101 · PROMPTABLE &amp; IN-CONTEXT SEGMENTATION", paras=[
  "<b>The idea.</b> Detection draws a box; <b>segmentation</b> gives a mask, the exact pixels that belong to each object. The Segment Anything family made masks “promptable”: click a point or draw a box and the model returns the object under it, with no training on your species. Newer versions such as <b>SAM 3</b> also take short text prompts (“fish”) and follow objects through video. That's how <b>Detail</b> (Behaviour classification, above) cuts each animal out of its background before encoding it.",
  "<b>In-context is the next step.</b> Some things are hard to name in words but easy to show. <b>In-context segmentation</b> gives the model one or more example images <i>with</i> their masks, and it finds the matching regions in a new image by visual correspondence. That's <b>SAYD</b> (Transferable CV/ML, above): show it a masked example of, say, a particular coral morphology and ask for more. No retraining, no vocabulary.",
  "<b>Watch for:</b> a mask isn't an identity (tracking which fish is which is a separate job), web-trained models still drift on murky, blue-green water, and “zero-shot” scores on someone else's benchmark aren't scores on your footage. <b>For your reef video:</b> use promptable masks to crop fish cleanly, then classify what pairs of crops are doing. Score masks on a few hundred of your own frames first, grouped by site and day.",
 ]),
]),
dict(title="Datasets, tools and code", sub="thresholds and a closest-animal fix", items=[
 dict(kind="short", tags=[("PEER REVIEWED",1),("DATASET / BENCHMARK",0)], arch=dict(item_type="dataset", realms=["Terrestrial"], modalities=["Acoustics"], tasks=["Species detection"], study_type="Dataset", taxa=["Birds"], methods=["BirdNET","confidence thresholds","expert validation"], topics=["Colombian Amazon","agroforestry","underrepresented regions"], found_by="B"),
  label="Validated BirdNET thresholds for 76 Amazonian forest birds (Sci Data, 24 Nov).",
  text="Tebbutt … Symes (13 authors) tested BirdNET 2.4 on 156 forest-dependent species and publish <b>95% confidence thresholds</b> for the 76 it detected reliably, plus <b>7,712 validated true positives</b> and 120 h of continuous agroforestry recordings. Useful for training and for calibration studies. [[doi:10.1038/s41597-026-08778-9|https://doi.org/10.1038/s41597-026-08778-9]]"),
 dict(kind="short", tags=[("PEER REVIEWED",1),("METHODS / TOOL",0)], arch=dict(item_type="paper", realms=["Terrestrial"], modalities=["Video / imagery"], tasks=["Monitoring"], study_type="Methods / tool", taxa=["Mammals"], methods=["camera trap distance sampling","order statistics","simulation"], topics=["density estimation","groups in frame","detection heterogeneity"], found_by="B"),
  label="Camera-trap distance sampling when several animals share the frame (Methods Ecol Evol, 26 Nov).",
  text="Ramsey &amp; Cally note that the animal closest to a motion-triggered camera usually fires it. Standard CTDS showed some negative bias (≤10%) in simulations; their availability model using only the nearest individual's distance was about unbiased with near-nominal coverage, and needs one distance per image. [[doi:10.1111/2041-210x.70456|https://doi.org/10.1111/2041-210x.70456]]"),
]),
dict(title="Critiques and nulls", sub="the baseline strikes back", items=[
 dict(kind="main", tags=[("PREPRINT",0),("ICYMI",0),("CRITIQUE / EVALUATION",0)],
  head="Training-free motion statistics match self-supervised behaviour encoders",
  byline="Ziwen Chen · arXiv (cs.CV) · v1 18 Nov 2026",
  body=[
   "Self-supervised behaviour encoders are often trained on, or fed, hand-built movement features. Do they beat those ingredients in a fair fight? Under a <b>preregistered</b> protocol (same representation size, one shared classifier), a plain training-free recipe (generic per-frame measurements of position, speed, turning, body shape and between-animal relations, summarised over fixed time windows and reduced with PCA) was pitted against BAMS and hBehaveMAE.",
   "On the CalMS21 mouse benchmark it scored <b>85.8 macro-F1 vs 82.4</b> for the best encoder, tied with four labelled videos, and led when the annotator changed or new behaviours had to be learned from a few videos. It also won on MABe22 mouse triplets (83.7 vs 80.3), fly groups (51.6 vs 48.2) and a synthetic basketball benchmark (68.8 vs 64.7), though hBehaveMAE stayed better for the shortest movements.",
  ],
  caveats="Single-author preprint (posted last week, so ICYMI). Lab benchmarks built on clean tracked poses, nothing underwater. The claim is “not yet better”, not “useless”.",
  why="Before you reach for a big encoder, try summary statistics of your tracks over a few time windows as a baseline. If the fancy model can't beat it, your reviewers will ask why you used it. Sass aside, this is the most useful control you'll run all year.",
  arch=dict(title="Training-free motion statistics match self-supervised behavior encoders", item_type="preprint", modalities=["Video / imagery"], tasks=["Behaviour classification"], study_type="Evaluation", taxa=["Mammals","Insects"], methods=["self-supervised learning","hand-crafted features","PCA","preregistration","linear probe"], topics=["baselines","benchmarking","few-label learning"], relevance=3, found_by="A"),
  ref=[("arXiv:2611.24792","https://arxiv.org/abs/2611.24792")]),
]),
dict(title="Policy and ocean news", sub="short pointers", items=[
 dict(kind="short", arch=dict(item_type="news", realms=["Marine","Deep sea"], topics=["BBNJ","High Seas Treaty","COP1"], found_by="A"),
  label="Nigeria deposits its High Seas Treaty ratification ahead of COP1 (24 Nov).",
  text="Nigeria's UN ambassador handed over the instrument in New York on Tuesday, making it a party to the BBNJ Agreement (in force since 17 Jan 2026), which lets countries propose marine protected areas in international waters. Premium Times reports more than 100 ratifications and the first Conference of the Parties on 11–22 Jan 2027. [[Premium Times|https://www.premiumtimesng.com/business/business-news/928016-exclusive-nigeria-submits-bbnj-treaty-ratification-instrument-to-un.html]]"),
 dict(kind="short", arch=dict(item_type="news", realms=["Deep sea","Marine"], topics=["ISA","deep-sea mining","Mining Code"], found_by="A"),
  label="Seabed mining rules: still arguing over what “protect the environment” means (25 Nov).",
  text="The ISA facilitators' report on draft regulation 44ter, the Mining Code's strategic environmental goal, shows most delegations backing a goal framed around <i>ecosystem integrity</i>, while others want plainer UNCLOS wording; the facilitators propose a compromise that names both. No commercial mining has been approved. [[ISA report (PDF)|https://isa.org.jm/wp-content/uploads/2026/11/2026-11-25_FoP-Group-for-DR-44ter_Report-to-Council.pdf]]"),
]),
dict(title="Conferences, workshops, events and training", sub="dates checked 30 Nov", items=[
 dict(kind="short", arch=dict(item_type="event", realms=["Marine"], modalities=["Acoustics"], topics=["DCLDE","marine mammal acoustics","data challenges"], found_by="A"),
  label="DCLDE 2027, Ithaca NY, 1–6 Aug 2027: abstracts due 14 Feb.",
  text="The workshop on detection, classification, localisation and density estimation of marine mammals from passive acoustics, hosted at Cornell, with open data challenges on each task. The challenges page gives 14 Feb 2027 for workshop and abstract submissions (the event page still shows a tentative 1 Mar), with decisions by 5 Apr. [[dclde.org|https://www.dclde.org/challenges-and-data-sets]]"),
]),
dict(title="Funding radar", sub="for a QMUL 2nd-year PhD", items=[
 dict(kind="short", arch=dict(item_type="funding", topics=["SEB","Company of Biologists","travel grant"], found_by="A"),
  label="SEB / Company of Biologists Travel Grant: up to £800, current round closes 31 Dec.",
  text="For SEB student and early-career members: conferences, career workshops, research trips and lab visits, now also online registration fees. The current window runs 1 Oct–31 Dec 2026. Membership is required, so factor that in. [[sebiology.org|https://www.sebiology.org/grants/apply-for-funding.html]]"),
]),
dict(title="Catch-up", sub="five must-reads you may have missed 🧭", items=[
 dict(kind="main", tags=[("PEER REVIEWED",1),("2003",0),("FOUNDATIONAL",0),("INTERACTION NETWORKS",0)],
  head="The nested assembly of plant–animal mutualistic networks",
  byline="Bascompte, Jordano, Melián &amp; Olesen · PNAS · 2003",
  body=["Across <b>52 mutualistic networks</b>, the authors found a striking pattern: they are highly <b>nested</b>. Specialists interact with subsets of the partners that generalists use, which builds asymmetric links around a cohesive core. Networks were neither random nor split into tight parallel compartments, and nestedness grew with the number of interactions.",
        "Why it mattered: it gave network ecology its signature structure and one of its most used metrics. This week's foundational pick (pre-2016), and the natural partner to ELEFANT above."],
  caveats="Nestedness metrics are sensitive to sampling effort and network size, and later work debated null models. Plant–animal mutualisms only.",
  why="When your classifiers start producing interaction edges, nestedness and modularity are the first two numbers anyone will ask for. Know what they mean and how sampling bends them.",
  extra=[("SINCE THEN","Bastolla et al. (2009) argued that this architecture minimises competition and increases biodiversity. [[doi:10.1038/nature07950|https://doi.org/10.1038/nature07950]]"),
         ("READING LEVEL","Worth a full read")],
  arch=dict(interest_area="Community ecology theory: interaction networks", realms=["Terrestrial"], tasks=["Network construction"], study_type="Empirical / field", taxa=["Plants","Insects","Birds"], methods=["network analysis","nestedness","null models"], topics=["mutualistic networks","pollination","seed dispersal"]),
  ref=[("PNAS, 2003 · doi:10.1073/pnas.1633576100","https://doi.org/10.1073/pnas.1633576100")]),
 dict(kind="main", tags=[("PEER REVIEWED",1),("2024",0),("METHODS / TOOL",0),("FOUNDATION MODELS",0)],
  head="BioCLIP: A Vision Foundation Model for the Tree of Life",
  byline="Stevens, Wu, Thompson, Campolongo, Song, Carlyn … Berger-Wolf, Chao &amp; Su · CVPR · 2024",
  body=["Most biology CV tools are bespoke. The authors released <b>TreeOfLife-10M</b>, then the largest ML-ready set of organism images, and trained <b>BioCLIP</b>, a vision–language model that learns from images paired with taxonomic text. Across fine-grained biology classification tasks it beat existing baselines by <b>16–17% absolute</b>, and its embeddings arranged themselves like the tree of life.",
        "Why it mattered: it showed that pairing images with structured biological knowledge yields a general-purpose biology backbone, and it became a standard comparison for biodiversity foundation models."],
  caveats="Species ID from mostly curated photos, not behaviour, interactions or underwater video, where performance drops.",
  why="If you need embeddings that know a wrasse from a goby before you add interaction labels, BioCLIP-style models are a strong starting point for few-shot probes.",
  extra=[("SINCE THEN","Gu et al. (2025) scaled it to BioCLIP 2 on 214 million images and found embeddings that line up with ecological traits such as beak size and habitat. [[arXiv:2505.23883|https://arxiv.org/abs/2505.23883]]"),
         ("READING LEVEL","Read the methods"),
         ("CODE/DATA","[[BioCLIP models, data and code|https://imageomics.github.io/bioclip/]]")],
  arch=dict(interest_area="Multimodal AI: biodiversity foundation models", realms=["Terrestrial","Marine","Freshwater"], modalities=["Video / imagery","Multimodal"], tasks=["Classification"], study_type="Methods / tool", taxa=["Multiple taxa"], methods=["CLIP","contrastive vision–language learning","foundation models"], topics=["TreeOfLife-10M","zero-shot","few-shot"]),
  ref=[("CVPR, 2024 · doi:10.1109/CVPR52733.2024.01836","https://doi.org/10.1109/CVPR52733.2024.01836")]),
 dict(kind="main", tags=[("PEER REVIEWED",1),("2020",0),("METHODS / TOOL",0),("UNDERWATER CV",0)],
  head="Automating the Analysis of Fish Abundance Using Object Detection: Optimizing Animal Ecology With Deep Learning",
  byline="Ditria, Lopez-Marcano, Sievers, Jinks, Brown &amp; Connolly · Frontiers in Marine Science · 2020",
  body=["An early, clean test of deep learning against people for counting fish on video. Using <b>6,080 annotations</b> of luderick in Queensland seagrass, object-detection models reached <b>F1 = 92.4%</b> on unseen footage from the training estuary and <b>92.3%</b> in a different estuary. On single images the model beat marine experts by 7.1% and citizen scientists by 13.4%.",
        "Why it mattered: it convinced many aquatic ecologists that underwater detection was ready for real survey work, and that it can transfer between sites."],
  caveats="One target species in fairly clear water, and abundance rather than behaviour. Two estuaries is a modest test of transfer.",
  why="A model study design for your first chapter: compare against experts and volunteers, test on a second site, and report both. The data are public.",
  extra=[("SINCE THEN","Lopez-Marcano et al. (2021) added object tracking to the same kind of pipeline to follow fine-scale fish movement in the field. [[doi:10.1002/ece3.7656|https://doi.org/10.1002/ece3.7656]]"),
         ("READING LEVEL","Read the methods"),
         ("CODE/DATA","[[luderick-seagrass dataset (GitHub)|https://github.com/globalwetlands/luderick-seagrass]]")],
  arch=dict(interest_area="Transferable CV/ML: underwater detection", realms=["Marine"], modalities=["Video / imagery"], tasks=["Detection","Monitoring"], study_type="Methods / tool", taxa=["Fish"], methods=["object detection","deep learning","human comparison"], topics=["fish abundance","seagrass","transfer across sites"]),
  ref=[("Front Mar Sci, 2020 · doi:10.3389/fmars.2020.00429","https://doi.org/10.3389/fmars.2020.00429")]),
 dict(kind="main", tags=[("PEER REVIEWED",1),("2018",0),("EXPERIMENT",0),("DRONES",0)],
  head="Drones count wildlife more accurately and precisely than humans",
  byline="Hodgson, Mott, Baylis, Pham, Wotherspoon … Koh (10 authors) · Methods in Ecology and Evolution · 2018",
  body=["A beautifully simple experiment: life-sized <b>replica seabird colonies</b> with a known number of fake birds, counted by people on the ground and from drone imagery. Drone-derived counts were <b>43–96% more accurate</b> than ground counts, more precise, and could be semi-automated with high accuracy.",
        "Why it mattered: known ground truth settled a debate that field comparisons couldn't, and it helped make drones a default survey tool."],
  caveats="Decoys don't move, hide or flush, and a single colony type. Real animals add disturbance and detection problems.",
  why="When you validate a classifier, the gold standard is a dataset where you <i>know</i> the answer. Staged or synthetic ground truth is worth considering for rare interactions.",
  extra=[("SINCE THEN","Corcoran et al. (2021) synthesised automated wildlife detection from drones and mapped its opportunities and constraints. [[doi:10.1111/2041-210X.13581|https://doi.org/10.1111/2041-210X.13581]]"),
         ("READING LEVEL","Skim the abstract")],
  arch=dict(interest_area="Emerging tools: drones and remote sensing", realms=["Marine","Terrestrial"], modalities=["Remote sensing","Video / imagery"], tasks=["Detection","Monitoring"], study_type="Experimental", taxa=["Birds"], methods=["drones","replica colonies","semi-automated counting"], topics=["population counts","ground truth","survey accuracy"]),
  ref=[("Methods Ecol Evol, 2018 · doi:10.1111/2041-210X.12974","https://doi.org/10.1111/2041-210X.12974")]),
 dict(kind="main", tags=[("PEER REVIEWED",1),("2020",0),("SYSTEMATIC REVIEW",0),("CORAL RESTORATION",0)],
  head="Coral restoration – A systematic review of current methods, successes, failures and future directions",
  byline="Boström-Einarsson, Babcock, Bayraktarov, Ceccarelli, Cook, Ferse … McLeod (15 authors) · PLOS ONE · 2020",
  body=["The go-to map of coral restoration practice, combining peer-reviewed studies, grey literature and a practitioner survey. Projects were mostly short (<b>60% monitored for under 18 months</b>) and small (median <b>100 m²</b>), focused on fast-growing branching corals (59%), with survival of 60–70%. The field's growing pains: unclear objectives, poor standardised monitoring and designs that didn't match their aims.",
        "Why it mattered: it gave restoration a shared baseline and a blunt warning that restoration is no replacement for climate action."],
  caveats="Reporting bias towards successes, and survival isn't ecosystem function.",
  why="Your soundscape and video work is exactly the long-term, function-level monitoring this review says restoration lacks. Cite it when you justify why.",
  extra=[("SINCE THEN","Suggett &amp; van Oppen (2022) horizon-scanned fast-moving approaches such as assisted evolution and symbiont manipulation (see this week's symbiont preprint). [[doi:10.1042/ETLS20210240|https://doi.org/10.1042/ETLS20210240]]"),
         ("READING LEVEL","Read the methods")],
  arch=dict(interest_area="Coral reef ecology and restoration", realms=["Coral reef","Marine"], study_type="Review", taxa=["Corals"], methods=["systematic review","practitioner survey"], topics=["coral restoration","monitoring","project design"]),
  ref=[("PLOS ONE, 2020 · doi:10.1371/journal.pone.0226631","https://doi.org/10.1371/journal.pone.0226631")]),
]),
]
SIGNOFF_TITLE = "Back to the surface 🌊"
SIGNOFF = signoff_lines(first_issue=False)
DISCLAIMER = "Summaries draw on abstracts and publisher, preprint or organiser pages (accessed 30 Nov 2026). Preprints aren't peer reviewed. Funding and event details can change: confirm with the organiser and your research office, and check sources before citing."
IMPRINT = "Literature Deep Dive · made for A. du Luart · Issue 006 · 30 Nov 2026"
