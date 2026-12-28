import json
import sys
from app import evaluate

attempt = int(sys.argv[1])
print(json.dumps(dict(actual=repr(evaluate(18, attempt)), control=repr(evaluate(21, attempt)))))
