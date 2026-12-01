import json, sys, os, collections
OUT = sys.argv[1]
D = os.path.join(OUT, 'data')
a = json.load(open(os.path.join(D, 'ages_summary.json')))
e = json.load(open(os.path.join(D, 'estimates.json')))
f = json.load(open(os.path.join(D, 'mention_frame_summary.json')))
u = json.load(open(os.path.join(D, 'undated_summary.json')))
c = json.load(open(os.path.join(D, 'check_against_text.json')))
s = json.load(open(os.path.join(D, 'crosscheck_sweet.json')))
m = a['main_definition_A']
N = collections.OrderedDict()
N['entries_total'] = a['entries_total']
N['entries_with_birth_year'] = a['entries_with_birth_year']
N['entries_with_dated_stay'] = a['entries_with_at_least_one_dated_stay']
N['dated_travellers'] = a['dated_travellers']
N['born_during_recorded_stay'] = a['born_during_recorded_stay_age_le0']
for th in (18, 16, 13):
    N['under_%d' % th] = m['under_%d' % th]['count_including_born_during_stay']
    N['share_under_%d' % th] = m['under_%d' % th]['share_of_dated']
    N['under_%d_excluding_born_during_stay' % th] = m['under_%d' % th]['count_excluding_born_during_stay']
    N['share_under_%d_excluding_born_during_stay' % th] = m['under_%d' % th]['share_of_dated_excl']
    N['age_%d_or_less_boundary_inclusive' % th] = m['under_%d' % th]['count_boundary_inclusive_age_le_%d' % th]
N['age_median'] = float(a['age_median']); N['age_mean'] = a['age_mean']; N['age_quartiles'] = a['age_quartiles']
N['age_mean_excluding_born_during_stay'] = a['age_mean_excluding_age_le0']
N['age_bands'] = a['age_bands']
for lab, key in (('B', 'B_first_year_in_italy'), ('C', 'C_tour_start')):
    for th in (18, 16, 13):
        N['alt_%s_under_%d' % (lab, th)] = a['alternative_definitions'][key]['under_%d' % th]
for th in (18, 16, 13):
    N['under_%d_under_all_three_definitions' % th] = a['under_%d_under_all_three_definitions' % th]
    N['under_%d_under_any_definition' % th] = a['under_%d_under_any_definition' % th]
N['firm_dates_subset_n'] = a['firm_dates_subset']['n']
N['firm_dates_subset_under_18'] = a['firm_dates_subset']['under_18']
N['under_18_excl_born_soft_birth_years_pm2_low_high'] = a['sensitivity_soft_birth_years_pm2']['under_18_excl_born_during_stay_low_high']
N['under_18_dictionary_headwords'] = a['dictionary_headword_entries_under_18']
N['under_18_extracted_by_explorer'] = a['dated_travellers'] and (N['under_18'] - a['dictionary_headword_entries_under_18'])
N['under_18_excl_born_dictionary_headwords'] = a['dictionary_headword_entries_under_18_excluding_born_during_stay']
N['share_not_headword_under_18'] = a['share_not_a_dictionary_headword']['under_18']
N['share_not_headword_under_18_excluding_born_during_stay'] = a['share_not_a_dictionary_headword']['under_18_excluding_born_during_stay']
N['share_not_headword_aged_18_plus'] = a['share_not_a_dictionary_headword']['aged_18_or_more']
N['under_18_female'] = a['under_18_by_gender'].get('Female', 0); N['under_18_male'] = a['under_18_by_gender'].get('Male', 0)
N['under_18_with_parent_entry_overlapping'] = a['under_18_with_parent_entry_overlapping']
N['under_18_extracted_from_spouse_entry'] = a['under_18_extracted_from_spouse_entry']
N['mention_frame_entries'] = e['frame_units_total']
N['mention_terms_matched'] = f['hits_after_removing_duplicate_texts']
N['mention_core_terms_matched'] = f['core_hits_after_removing_duplicate_texts']
N['mention_core_entries'] = f['entries_with_core_hit_after_removing_duplicate_texts']
N['mention_sample_size'] = e['sample_size']
for k in 'YPUEAN':
    N['mention_sample_code_' + k] = e['codes'].get(k, 0)
t = e['explicit_or_probable']
N['mention_entries_explicit_or_probable_point'] = t['entries_point']; N['mention_entries_explicit_or_probable_low'] = t['entries_95_low']
N['mention_entries_explicit_or_probable_high'] = t['entries_95_high']; N['mention_persons_explicit_or_probable_point'] = t['persons_minimum_point']
t = e['explicit_probable_or_unresolved']
N['mention_entries_incl_unresolved_point'] = t['entries_point']; N['mention_entries_incl_unresolved_low'] = t['entries_95_low']
N['mention_entries_incl_unresolved_high'] = t['entries_95_high']; N['mention_persons_incl_unresolved_point'] = t['persons_minimum_point']
N['mention_low_signal_strata_sampled'] = e['low_signal_strata_sample']['n']
N['mention_low_signal_strata_positive'] = e['low_signal_strata_sample']['explicit_probable_or_unresolved']
ue = e['undated_entries']
N['undated_with_parent_entries'] = ue['undated_entries_travelling_with_a_parent_entry']
N['undated_settled_by_rule'] = ue['settled_by_marriage_rule_as_under_18']
N['undated_rule_validation'] = ue['rule_validation_on_dated_entries']
for k in ('M', 'Mp', 'A', 'X'):
    N['undated_sample_code_' + k] = ue['hand_sample_codes'].get(k, 0)
N['undated_minors_low'] = ue['total_low']; N['undated_minors_central'] = ue['total_central']; N['undated_minors_high'] = ue['total_high']
hc = e['under_18_list_hand_check']['results']
N['hand_check_supported'] = hc.get('supported', 0); N['hand_check_not_supported'] = hc.get('not supported', 0); N['hand_check_not_checkable'] = hc.get('not checkable', 0)
N['birth_year_heading_text_same_as_table'] = c['birth_year_heading_vs_table']['same']
N['birth_year_heading_text_different_parser_artefacts'] = c['birth_year_heading_vs_table']['different']
N['published_ages_sweet_same_of_compared'] = [s['same_minimum_age'], s['entries_in_both']]
low_total = N['under_18'] + N['undated_minors_low'] + round(N['mention_persons_explicit_or_probable_point'])
high_total = N['under_18'] + N['undated_minors_high'] + round(N['mention_persons_incl_unresolved_point'])
N['minors_recorded_in_explorer_material_rough_low_high'] = [low_total, high_total]
res = collections.OrderedDict()
res['pid'] = 439469356212
res['status'] = 'evidence added'
res['headline'] = ('In the Grand Tour Explorer (6,007 entries derived from Ingamells\' Dictionary), 2,431 entries have a birth year and '
                   'a dated stay; %d of them (%.1f%%) were under 18 at their first recorded year of travel, %d under 16 and %d under 13 '
                   '(%d, %d and %d if the %d children born during the recorded stay are left out). Only %d of the %d are headword '
                   'entries of the printed Dictionary: %.0f%% of the under-18s, against %.0f%% of the adults, were recovered from inside '
                   'someone else\'s entry. A further 258 entries without birth year travelled with a parent (an estimated %d to %d of '
                   'them minors), and minors with no entry at all are recorded in an estimated %d to %d entry texts.'
                   % (N['under_18'], 100 * N['share_under_18'], N['under_16'], N['under_13'], N['under_18_excluding_born_during_stay'],
                      N['under_16_excluding_born_during_stay'], N['under_13_excluding_born_during_stay'], N['born_during_recorded_stay'],
                      N['under_18_dictionary_headwords'], N['under_18'], 100 * N['share_not_headword_under_18'],
                      100 * N['share_not_headword_aged_18_plus'], N['undated_minors_low'], N['undated_minors_high'],
                      round(N['mention_entries_explicit_or_probable_low']), round(N['mention_entries_incl_unresolved_high'])))
res['numbers'] = N
res['sources'] = [
    'https://purl.stanford.edu/zw306dd1178 (Primary Dataset for Explorer in WMT, version 2, CC BY-NC-ND 4.0)',
    'https://purl.stanford.edu/mz598ph0356 (data for Rosemary Sweet\'s essay, version 1; used for a cross-check)',
    'https://github.com/cestastanford/grandtour commit 47ad321578eaf50298f982abbd4fe1c5756c2017, dump/grandtour/entries.bson (entry texts; none redistributed)',
    'https://doi.org/10.21627/2024wmt (Ceserani, A World Made by Travel, 2024; chapters read at https://ceserani.github.io/gt-book/)',
    'https://doi.org/10.1080/17585716.2024.2331989 (Grenby 2024; abstract only, via https://api.openalex.org/works/W4394693562)']
res['limits'] = [
    'The Explorer inherits the selection of Ingamells\' Dictionary: nothing here measures children who travelled but are absent from that book.',
    'Only 40.5% of entries (2,431 of 6,007) have both a birth year and a dated stay; the age counts describe that subset.',
    'Age is first recorded year minus birth year; the age in completed years on arrival is that number or one less. 617 of the 2,431 birth years carry a marker (559 of them "c.").',
    'For 1,994 of the 2,431 dated travellers the first dated row is a place in Italy; the journey from home began earlier and is not in the table. For the other 437 it is a departure or a stop on the way, and in 122 of those the year is earlier than the first year in Italy.',
    '102 of the 295 under-18s were born during the recorded stay (age 0 or less): children present in Italy, not travellers who set out as children.',
    '9 under-18 rows are entries made from a spouse\'s entry; in at least 4 the first year is the spouse\'s. In a hand check of 40 under-18 rows, 37 were supported by the entry text, 2 were not, 1 could not be checked.',
    'The estimates for undated entries and for mentions rest on hand classification by one reader (an AI agent) of samples of 50 and 210 units; no second coder.',
    'The mention search covers entries containing one of a fixed list of English kin and child words; a child named with none of those words is outside the frame.',
    'The full text of the source paper was not read (publisher blocks scripts; repository certificate failed); the claim is taken from the abstract.',
    'Entry texts come from a public repository dump, not from the licensed deposit; they are not redistributed here.']
json.dump(res, open(os.path.join(OUT, 'result.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(res['headline']); print(json.dumps(N)[:3000])
