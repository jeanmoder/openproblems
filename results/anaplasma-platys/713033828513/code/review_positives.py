"""Host x country and vector x country positives reported by the review,
transcribed from Tables 1 and 2 of Mnisi, Makgabo & Byaruhanga 2026
(Parasites & Vectors, doi:10.1186/s13071-026-07278-4, open access, read from
Europe PMC full text PMC13020140 in this session).

Each entry is (host_or_vector_as_printed, country, review_table).
host_group is this project's normalisation of the review's host label.
"""

# --- Table 1: vertebrate hosts ---------------------------------------------
HOSTS = [
    # (review host label, host_group, country)
    ("Domestic dog", "dog", c) for c in [
        "Egypt", "Algeria", "Angola", "Ghana", "Senegal", "Zambia",
        "South Africa", "Cape Verde", "Malawi", "Nigeria", "Cote d'Ivoire",
        "Kenya", "Uganda", "Sudan", "Democratic Republic of the Congo",
        "Tunisia", "Chad", "Gabon", "Ethiopia", "Mauritius"]
] + [
    ("Human", "human", "South Africa"),
] + [
    ("Cattle", "cattle", c) for c in [
        "Cameroon", "Angola", "Kenya", "Morocco", "Zambia", "Nigeria",
        "Mozambique", "Egypt", "Algeria", "Senegal", "South Africa",
        "Uganda", "Tunisia"]
] + [
    ("Sheep", "sheep/goat", c) for c in
    ["Senegal", "Egypt", "Kenya", "Tunisia", "South Africa"]
] + [
    ("Goat", "sheep/goat", c) for c in ["Kenya", "Senegal", "Tunisia"]
] + [
    ("Camel", "camel", c) for c in ["Egypt", "Algeria", "Nigeria", "Tunisia"]
] + [
    ("Sable antelope", "wild ruminant", "Zambia"),
    ("Grant's gazelle", "wild ruminant", "Kenya"),
    ("Impala", "wild ruminant", "South Africa"),
    ("African buffalo", "wild ruminant", "Mozambique"),
    ("African buffalo", "wild ruminant", "Egypt"),
    ("African buffalo", "wild ruminant", "South Africa"),
    ("Kudu", "wild ruminant", "South Africa"),
    ("Zebra", "other", "South Africa"),
    ("Warthog", "other", "South Africa"),
    ("Elephant", "other", "South Africa"),
    ("Lion", "other carnivore", "South Africa"),
    ("Leopard", "other carnivore", "South Africa"),
    ("Bat-eared fox", "other carnivore", "Namibia"),
    ("Brown hyena", "other carnivore", "Namibia"),
    ("Spotted hyena", "other carnivore", "Namibia"),
]

# --- Table 2: ticks and fleas ----------------------------------------------
# (species as printed, normalised species, country, origin of the arthropod)
VECTORS = [
    ("R. sanguineus s.l.", "Rhipicephalus sanguineus s.l.", "Tunisia", "Dog"),
    ("R. sanguineus s.l.", "Rhipicephalus sanguineus s.l.", "Cameroon", "Cattle"),
    ("R. sanguineus s.l.", "Rhipicephalus sanguineus s.l.", "Democratic Republic of the Congo", "Dog"),
    ("R. sanguineus s.l.", "Rhipicephalus sanguineus s.l.", "Malawi", "Dog"),
    ("R. sanguineus s.l.", "Rhipicephalus sanguineus s.l.", "South Africa", "Dog"),
    ("R. sanguineus s.l.", "Rhipicephalus sanguineus s.l.", "Morocco", "Dog"),
    ("R. sanguineus s.l.", "Rhipicephalus sanguineus s.l.", "Cote d'Ivoire", "Dog"),
    ("R. sanguineus s.l.", "Rhipicephalus sanguineus s.l.", "Algeria", "Dog"),
    ("R. annulatus", "Rhipicephalus annulatus", "Egypt", "Cattle"),
    ("R. annulatus", "Rhipicephalus annulatus", "Algeria", "Cattle"),
    ("R. annulatus", "Rhipicephalus annulatus", "Egypt", "Donkey"),
    ("R. pulchellus", "Rhipicephalus pulchellus", "Kenya", "Livestock"),
    ("R. pravus", "Rhipicephalus pravus", "Kenya", "Livestock"),
    ("R. evertsi evertsi", "Rhipicephalus evertsi", "Kenya", "Livestock"),
    ("R. microplus", "Rhipicephalus microplus", "Guinea", "Cattle"),
    ("R. microplus", "Rhipicephalus microplus", "Cameroon", "Cattle"),
    ("R. camicasi", "Rhipicephalus camicasi", "Kenya", "Dog"),
    ("R. humeralis", "Rhipicephalus humeralis", "Cote d'Ivoire", "Dog"),
    ("R. simus", "Rhipicephalus simus", "Cote d'Ivoire", "Dog"),
    ("Hae. leachi", "Haemaphysalis leachi", "Uganda", "Dog"),
    ("Hae. leachi", "Haemaphysalis leachi", "Cote d'Ivoire", "Dog"),
    ("Hy. excavatum", "Hyalomma excavatum", "Egypt", "Cattle"),
    ("Hy. dromedarii", "Hyalomma dromedarii", "Algeria", "Camel"),
    ("C. felis felis (flea)", "Ctenocephalides felis felis", "Ethiopia", "Environment"),
    ("P. irritans (flea)", "Pulex irritans", "Ethiopia", "Environment"),
    ("C. felis canis (flea)", "Ctenocephalides felis canis", "Ethiopia", "Environment"),
]

# Countries the review names as having any A. platys / A. platys-like detection
COUNTRIES_25 = ["Algeria", "Egypt", "Morocco", "Sudan", "Tunisia", "Nigeria",
                "Senegal", "Ghana", "Guinea", "Cote d'Ivoire", "Chad", "Gabon",
                "Angola", "Cameroon", "Democratic Republic of the Congo",
                "Kenya", "Malawi", "Ethiopia", "Mozambique", "Zambia",
                "Uganda", "Namibia", "South Africa", "Cape Verde", "Mauritius"]

# GenBank spells some of these differently; map review spelling -> GenBank spelling
COUNTRY_ALIASES = {
    "Cote d'Ivoire": ["Cote d'Ivoire", "Ivory Coast", "Cote dIvoire", "Côte d'Ivoire"],
    "Democratic Republic of the Congo": ["Democratic Republic of the Congo", "DRC",
                                         "Congo", "Zaire"],
    "Cape Verde": ["Cape Verde", "Cabo Verde"],
}

AFRICA = set(COUNTRIES_25) | {
    "Benin", "Botswana", "Burkina Faso", "Burundi", "Central African Republic",
    "Comoros", "Djibouti", "Equatorial Guinea", "Eritrea", "Eswatini",
    "Gambia", "Guinea-Bissau", "Lesotho", "Liberia", "Libya", "Madagascar",
    "Mali", "Mauritania", "Niger", "Republic of the Congo", "Rwanda",
    "Sao Tome and Principe", "Seychelles", "Sierra Leone", "Somalia",
    "South Sudan", "Tanzania", "Togo", "Western Sahara", "Zimbabwe",
    "Burundi", "Ivory Coast", "Cabo Verde", "Swaziland", "DRC",
}
