"""Explicit host / tick / marker normalisation tables for the A. platys harvest.

Every rule here is applied by parse.py and dumped to OUT/mapping_hosts.csv and
OUT/mapping_markers.csv so a reader can audit or overrule any single decision.

Host groups are the nine asked for:
  dog | other carnivore | cattle | sheep/goat | camel | wild ruminant | human | tick | other

Definitions used (stated so they can be disputed):
  * "cattle"        = domestic bovine, i.e. Bos taurus, Bos indicus, unspecified
                      "cattle"/"bovine"/"cow", AND domestic Asian water buffalo
                      Bubalus bubalis / unspecified "buffalo". Pooling Bubalus with
                      Bos is a judgement call: the review's groEL claim is about a
                      "bovine-associated" clade, so domestic bovines are kept
                      together. host_species keeps them apart and the association
                      test is re-run with Bubalus excluded as a sensitivity check.
  * "wild ruminant" = free-ranging wild Artiodactyla (deer, antelope, gazelle,
                      ibex, African buffalo Syncerus caffer).
  * "other carnivore" = Carnivora other than domestic dog (cat, red fox,
                      crab-eating fox, hyena, lion, leopard...).
  * "tick"          = the sequenced sample was a tick (or tick pool), whatever
                      animal the tick was taken off; the tick species goes in
                      tick_species and the animal it fed on in tick_host.
  * "other"         = non-tick arthropods (mosquitoes, tabanid flies), horse,
                      wild boar, rodents, armadillo, and anything else.
  * ""              = no host information in the record (reported as "unknown").
"""
import re

# ---------------------------------------------------------------------------
# 1. Exact host strings -> (host_species, host_group).  Keys are lower-cased,
#    whitespace-collapsed versions of the /host, /isolation_source or organism
#    text.  Taken from the 96 distinct /host and 90 distinct /isolation_source
#    values actually present in the harvest (see survey.txt).
# ---------------------------------------------------------------------------
HOST_EXACT = {
    # --- dog -------------------------------------------------------------
    "canis lupus familiaris": ("Canis lupus familiaris", "dog"),
    "canis lupus familiaris (dog)": ("Canis lupus familiaris", "dog"),
    "canis lupus familiaris (dog)".title().lower(): ("Canis lupus familiaris", "dog"),
    "canis familiaris": ("Canis lupus familiaris", "dog"),
    "canis familiaris (dog)": ("Canis lupus familiaris", "dog"),
    "canis familiaris (domestic dog)": ("Canis lupus familiaris", "dog"),
    "domestic dog (canis lupus familiaris)": ("Canis lupus familiaris", "dog"),
    "dog": ("Canis lupus familiaris", "dog"),
    "dogs": ("Canis lupus familiaris", "dog"),
    "domestic dog": ("Canis lupus familiaris", "dog"),
    "stray dog": ("Canis lupus familiaris", "dog"),
    "dog; owned": ("Canis lupus familiaris", "dog"),
    "dog-blood": ("Canis lupus familiaris", "dog"),
    "dog blood": ("Canis lupus familiaris", "dog"),
    "clinical dog blood": ("Canis lupus familiaris", "dog"),
    "canine": ("Canis lupus familiaris", "dog"),
    "canines": ("Canis lupus familiaris", "dog"),
    "canine blood": ("Canis lupus familiaris", "dog"),
    "dog with clinical ehrlichiosis": ("Canis lupus familiaris", "dog"),
    "blood of a dog with clinical ehrlichiosis": ("Canis lupus familiaris", "dog"),
    # --- other carnivore --------------------------------------------------
    "cat": ("Felis catus", "other carnivore"),
    "domestic cat": ("Felis catus", "other carnivore"),
    "felis catus": ("Felis catus", "other carnivore"),
    "vulpes vulpes": ("Vulpes vulpes", "other carnivore"),
    "vulpes vulpes (red fox)": ("Vulpes vulpes", "other carnivore"),
    "cerdocyon thous": ("Cerdocyon thous", "other carnivore"),
    # --- cattle (domestic bovine, incl. Bubalus: see module docstring) ----
    "cattle": ("Bos sp. (unspecified cattle)", "cattle"),
    "cattle; indigenous": ("Bos sp. (unspecified cattle)", "cattle"),
    "cattle blood": ("Bos sp. (unspecified cattle)", "cattle"),
    "bovine": ("Bos sp. (unspecified cattle)", "cattle"),
    "cow": ("Bos sp. (unspecified cattle)", "cattle"),
    "beef cattle": ("Bos sp. (unspecified cattle)", "cattle"),
    "bos taurus": ("Bos taurus", "cattle"),
    "bos taurus taurus": ("Bos taurus", "cattle"),
    "bos indicus": ("Bos indicus", "cattle"),
    "bubalus bubalis": ("Bubalus bubalis", "cattle"),
    "bubalus bubalis (swamp buffalo)": ("Bubalus bubalis", "cattle"),
    "buffalo": ("Bubalus bubalis", "cattle"),
    # --- sheep / goat -----------------------------------------------------
    "sheep": ("Ovis aries", "sheep/goat"),
    "ovis aries": ("Ovis aries", "sheep/goat"),
    "goat": ("Capra hircus", "sheep/goat"),
    "capra hircus": ("Capra hircus", "sheep/goat"),
    # --- camel ------------------------------------------------------------
    "camel": ("Camelus dromedarius", "camel"),
    "camelus dromedarius": ("Camelus dromedarius", "camel"),
    "camelus sp.": ("Camelus sp.", "camel"),
    # --- wild ruminant ----------------------------------------------------
    "cervus elaphus": ("Cervus elaphus", "wild ruminant"),
    "cervus elaphus (red deer)": ("Cervus elaphus", "wild ruminant"),
    "red deer blood": ("Cervus elaphus", "wild ruminant"),
    "sable antelope": ("Hippotragus niger", "wild ruminant"),
    "sable antelope blood": ("Hippotragus niger", "wild ruminant"),
    "syncerus caffer": ("Syncerus caffer", "wild ruminant"),
    "aepyceros melampus": ("Aepyceros melampus", "wild ruminant"),
    "white tailed deer": ("Odocoileus virginianus", "wild ruminant"),
    "spanish ibex": ("Capra pyrenaica", "wild ruminant"),
    # --- human ------------------------------------------------------------
    "homo sapiens": ("Homo sapiens", "human"),
    "human": ("Homo sapiens", "human"),
    # --- other ------------------------------------------------------------
    "horse": ("Equus caballus", "other"),
    "horse blood": ("Equus caballus", "other"),
    "horse jugular vein blood": ("Equus caballus", "other"),
    "sus scrofa": ("Sus scrofa", "other"),
    "myodes glareolus": ("Myodes glareolus", "other"),
    "dasypus": ("Dasypus sp.", "other"),
    "dasypus novemcinctus": ("Dasypus novemcinctus", "other"),
    "anopheles sinensis": ("Anopheles sinensis", "other"),
    "armigeres subalbatus": ("Armigeres subalbatus", "other"),
    "culex tritaeniorhynchus": ("Culex tritaeniorhynchus", "other"),
    "aedes albopictus": ("Aedes albopictus", "other"),
    "tabanus megalops": ("Tabanus megalops", "other"),
    "biting fly": ("unidentified biting fly", "other"),
}

# Host strings that are *not* hosts (locations, methods, free text) -> unknown.
HOST_NONINFORMATIVE = {
    "blood", "whole blood", "edta blood", "blood sample", "infected blood",
    "periferal blood", "blod", "dried bloodspot", "spleen", "lesion", "dna",
    "natural / free-living", "cultivated land", "domestic animal",
    "dairy animal", "riyadh and eastern region", "el-gharbia", "lanwr",
    "jalingo, nigeria", "total tick specimen",
}

# Substring fallbacks, in order; first match wins. Used only when the exact
# table misses. (rule_name, compiled pattern, host_species, host_group)
HOST_PATTERNS = [
    ("dog_substr", r"\b(dog|canine|canis)\b", "Canis lupus familiaris", "dog"),
    ("cat_substr", r"\b(cat|felis catus)\b", "Felis catus", "other carnivore"),
    ("fox_substr", r"\b(fox|vulpes)\b", "Vulpes sp.", "other carnivore"),
    ("hyena_substr", r"\b(hyena|hyaena|crocuta|parahyaena)\b", "Hyaenidae sp.", "other carnivore"),
    ("cattle_substr", r"\b(cattle|bovine|bos |cow|calf|calves|buffalo|bubalus)\b", "Bos sp. (unspecified cattle)", "cattle"),
    ("sheepgoat_substr", r"\b(sheep|ovis|goat|capra hircus|caprine|ovine)\b", "Ovis/Capra sp.", "sheep/goat"),
    ("camel_substr", r"\b(camel|camelus)\b", "Camelus dromedarius", "camel"),
    ("wildrum_substr", r"\b(deer|cervus|antelope|gazelle|impala|kudu|syncerus|ibex|nanger|tragelaphus|hippotragus)\b", "wild ruminant sp.", "wild ruminant"),
    ("human_substr", r"\b(human|homo sapiens|patient|veterinarian)\b", "Homo sapiens", "human"),
    ("horse_substr", r"\b(horse|equus|donkey|equine)\b", "Equus sp.", "other"),
]

# ---------------------------------------------------------------------------
# 2. Tick / non-tick-arthropod recognition.  A record whose sampled material is
#    a tick gets host_group "tick"; TICK_CANON fixes the spellings and the
#    synonyms actually present in the harvest.
# ---------------------------------------------------------------------------
TICK_GENERA = ("rhipicephalus", "rhipisephalus", "rhipcephalus", "boophilus",
               "haemaphysalis", "hyalomma", "ixodes", "amblyomma", "dermacentor",
               "anocenter", "argas", "ornithodoros")
TICK_WORDS = ("tick", "ticks", "nymph", "nymphs", "larva", "engorged")

TICK_CANON = {
    # Rhipicephalus sanguineus complex. GenBank text is kept as given but
    # mapped to one label per taxon actually named; s.l. is NOT merged with
    # s.s. or with R. linnaei, because that distinction is one of the review's
    # explicit complaints.
    "rhipicephalus sanguineus": "Rhipicephalus sanguineus s.l.",
    "rhipicephalus sanguineus s.l.": "Rhipicephalus sanguineus s.l.",
    "rhipicephalus sanguineus sensu lato": "Rhipicephalus sanguineus s.l.",
    "rhipicephalus sanguineus (tick)": "Rhipicephalus sanguineus s.l.",
    "rhipicephalus sanguineus ticks": "Rhipicephalus sanguineus s.l.",
    "rhipicephalus sanguineus sensu stricto": "Rhipicephalus sanguineus s.s.",
    "rhipcephalus sanguineus sensu stricto": "Rhipicephalus sanguineus s.s.",
    "rhipicephalus linnaei": "Rhipicephalus linnaei",
    "brown dog tick": "Rhipicephalus sanguineus s.l.",
    "dog tick": "Rhipicephalus sanguineus s.l.",   # unverified; flagged
    "rhipicephalus microplus": "Rhipicephalus microplus",
    "rhipisephalus microplus": "Rhipicephalus microplus",
    "rhipisephalus microplus (tick)": "Rhipicephalus microplus",
    "rhipicephalus microplus (tick)": "Rhipicephalus microplus",
    "r. microplus": "Rhipicephalus microplus",
    "boophilus microplus": "Rhipicephalus microplus",
    "rhipicephalus decoloratus": "Rhipicephalus decoloratus",
    "rhipicephalus decoloratus (tick)": "Rhipicephalus decoloratus",
    "rhipicephalus evertsi": "Rhipicephalus evertsi",
    "rhipicephalus bursa": "Rhipicephalus bursa",
    "rhipicephalus turanicus": "Rhipicephalus turanicus",
    "rhipicephalus sp.": "Rhipicephalus sp.",
    "rhipicephalus sp. (tick)": "Rhipicephalus sp.",
    "haemaphysalis longicornis": "Haemaphysalis longicornis",
    "haemaphysalis cornigera": "Haemaphysalis cornigera",
    "haemaphysalis lagrangei": "Haemaphysalis lagrangei",
    "haemaphysalis leachi": "Haemaphysalis leachi",
    "hyalomma marginatum marginatum": "Hyalomma marginatum",
    "hyalomma lusitanicum": "Hyalomma lusitanicum",
    "hyalomma dromedarii": "Hyalomma dromedarii",
    "hyalomma excavatum": "Hyalomma excavatum",
    "ixodes persulcatus": "Ixodes persulcatus",
    "ixodes trianguliceps": "Ixodes trianguliceps",
    "amblyomma sculptum": "Amblyomma sculptum",
    "anocenter nitens": "Anocenter nitens",
    # unspecified
    "tick": "tick, species not stated",
    "ticks": "tick, species not stated",
    "whole tick specimen": "tick, species not stated",
    "total tick": "tick, species not stated",
    "tick body": "tick, species not stated",
}

NON_TICK_ARTHROPODS = ("anopheles", "armigeres", "culex", "aedes", "tabanus",
                       "mosquito", "flea", "pulex", "ctenocephalides", "louse",
                       "lice", "biting fly")

# Organisms in the harvest that are NOT Anaplasma -- these records are the host
# or vector's own gene (e.g. tick COI barcodes) and are excluded from every
# Anaplasma count, with a flag.
NON_ANAPLASMA_ORG_PATTERNS = (
    "rhipicephalus", "haemaphysalis", "hyalomma", "ixodes", "amblyomma",
    "dermacentor", "boophilus", "canis", "bos ", "bubalus", "homo sapiens",
)

# ---------------------------------------------------------------------------
# 3. Marker assignment. (marker_label, patterns on /gene, patterns on /product,
#    patterns on DEFINITION).  Applied in this order; a record can carry more
#    than one marker and the first match in this list becomes marker_primary.
# ---------------------------------------------------------------------------
MARKER_RULES = [
    ("16S rRNA",
     [r"^16s", r"^rrs$"],
     [r"16s ribosomal rna", r"^16s rrna"],
     [r"\b16s\b"]),
    ("groEL",
     [r"^groel$", r"^groesl$", r"^groes$"],
     [r"groel", r"groesl", r"chaperonin", r"heat shock protein", r"^60 kd"],
     [r"\bgroel\b", r"\bgroesl\b", r"heat shock protein", r"chaperonin"]),
    ("gltA",
     [r"^glta$"],
     [r"citrate synthase", r"citrate \(si\)-synthase"],
     [r"\bglta\b", r"citrate synthase"]),
    ("23S rRNA",
     [r"^23s", r"^rrl$"],
     [r"23s ribosomal rna"],
     [r"\b23s\b"]),
    ("msp2/p44",
     [r"^p44", r"^msp2$", r"^msp-2$"],
     [r"p44", r"msp2", r"msp-2"],
     [r"\bp44\b", r"\bmsp2\b", r"\bmsp-2\b"]),
    ("msp4",
     [r"^msp4$", r"^msp-4$"],
     [r"msp4", r"major surface protein 4"],
     [r"\bmsp4\b", r"\bmsp-4\b"]),
    ("msp5",
     [r"^msp5$", r"^msp-5$"],
     [r"msp5", r"major surface protein 5"],
     [r"\bmsp5\b"]),
    ("rpoB",
     [r"^rpob$"],
     [r"rpob", r"rna polymerase subunit beta"],
     [r"\brpob\b"]),
    ("pCS20",
     [r"^pcs20$"],
     [r"pcs20"],
     [r"\bpcs20\b"]),
    ("ankA",
     [r"^anka$"],
     [r"\banka\b"],
     [r"\banka\b"]),
    ("COI (arthropod barcode)",
     [r"^co[i1]$", r"^cox1$", r"^mt-co1$"],
     [r"cytochrome oxidase subunit i", r"cytochrome c oxidase subunit 1"],
     [r"cytochrome oxidase subunit i", r"\bcoi\b"]),
]

# A record longer than this with many CDS features is treated as a genome /
# multi-locus assembly rather than a single-marker amplicon.
GENOME_MIN_LEN = 20000
GENOME_MIN_CDS = 10


def norm(s):
    if not s:
        return ""
    return re.sub(r"\s+", " ", s.strip().lower())
