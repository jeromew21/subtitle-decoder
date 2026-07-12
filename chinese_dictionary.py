from dataclasses import dataclass
from populate import parsed_dict

@dataclass
class Entry:
    traditional: str
    simplified: str
    pinyin: str
    english: list[str]

cccedict = []
for line in parsed_dict:
    cccedict.append(Entry(
        line["traditional"], 
        line["simplified"], 
        line["pinyin"], 
        line["english"]))

def pinyin_syllable_fuzzy_match(query, original):
    if query == original:
        return 1
    # todo: match diacritics, but not needed for now
    if len(original) == 1 + len(query):
        if query.lower() == original[:-1].lower():
            return 2
        if query == original[:-1]:
            return 3
    return 0

def pinyin_fuzzy_match(query, original):
    original_list = original.split(" ")
    query_list = query.strip().split(" ")

    if len(query_list) == 1:
        if len(original_list) == 1:
            return pinyin_syllable_fuzzy_match(query_list[0], original_list[0])
        # then try non-spaces eg jieshao, which we won't use per-syllabble match
    
    if len(original_list) != len(query_list):
        return 0
    
    total = 0
    for i in range(len(original_list)):
        total += pinyin_syllable_fuzzy_match(query_list[i], original_list[i])
    return total



print(cccedict)

