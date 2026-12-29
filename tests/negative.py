from pathlib import Path
import sys
from jsonschema import ValidationError
sys.path.insert(0, 'scripts')
from validate import check, load

for field, value in [('id','invalid'), ('head','0'*40), ('files',[]), ('paths',[['inventory.reserve','orders.checkout']]), ('broken',['orders.checkout','unknown']), ('predictions',{})]:
    data = load('scenarios/S001.json')
    truth = load('ground-truth/S001.json')
    target = truth if field in truth else data
    target[field] = value
    try:
        check(data, truth)
    except (ValidationError,ValueError):
        continue
    raise ValueError('accepted malformed '+field)
print('Six invalid records rejected')
