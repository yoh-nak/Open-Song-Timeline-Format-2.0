"""OSTF draft v0.13: language-agnostic reviewed vocal metadata.
This validates tags and reviewed units; it NEVER guesses pronunciation.
BCP 47 subset validation (not a complete IANA registry resolver).
"""
import re
LANGUAGE_TAG = re.compile(r"^(?:[A-Za-z]{2,3}(?:-[A-Za-z]{4})?(?:-(?:[A-Za-z]{2}|[0-9]{3}))?(?:-[A-Za-z0-9]{5,8}|-[0-9][A-Za-z0-9]{3})*|und|mul)(?:-x(?:-[A-Za-z0-9]{1,8})+)?$",re.ASCII)

def validate_language_tag(tag):
    return isinstance(tag,str) and len(tag)<=128 and bool(LANGUAGE_TAG.fullmatch(tag))

def validate_vocal_metadata(item,uid):
    errors=[]
    if item.get('segmentation') is not None and item['segmentation'] not in ('mora','syllable','phoneme','custom'):
        errors.append('invalid segmentation: '+str(uid))
    if item.get('phoneticAlphabet') is not None and item['phoneticAlphabet'] not in ('IPA','X-SAMPA','vendor','other'):
        errors.append('invalid phoneticAlphabet: '+str(uid))
    if item.get('textDirection') is not None and item['textDirection'] not in ('ltr','rtl','auto'):
        errors.append('invalid textDirection: '+str(uid))
    if item.get('reading') is not None and not isinstance(item['reading'],str):
        errors.append('invalid pronunciation text: '+str(uid))
    return errors
