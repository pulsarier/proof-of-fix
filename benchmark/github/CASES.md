# Observations on public PRs

Each case links to the probe. Original and proposed observations are the first attempt. See results.csv for commit IDs.

| Case | GitHub PR | Issue | Original | Proposed | Verdict |
|---|---|---|---|---|---|
| [c01](c01/probe.py) | [davidhalter/parso#129](https://github.com/davidhalter/parso/pull/129) | [report](https://github.com/davidhalter/parso/issues/128) | `False` | `True` | confirmed |
| [c02](c02/probe.py) | [davidhalter/parso#176](https://github.com/davidhalter/parso/pull/176) | [report](https://github.com/davidhalter/parso/issues/175) | `False` | `True` | confirmed |
| [c03](c03/probe.py) | [davidhalter/parso#92](https://github.com/davidhalter/parso/pull/92) | [report](https://github.com/davidhalter/parso/issues/91) | `False` | `True` | confirmed |
| [c04](c04/probe.py) | [pallets/click#3507](https://github.com/pallets/click/pull/3507) | [report](https://github.com/pallets/click/issues/3059) | `False` | `True` | confirmed |
| [c05](c05/probe.py) | [pallets/click#3578](https://github.com/pallets/click/pull/3578) | [report](https://github.com/pallets/click/issues/1272) | `False` | `False` | passes_both |
| [c06](c06/probe.py) | [pallets/werkzeug#3147](https://github.com/pallets/werkzeug/pull/3147) | [report](https://github.com/pallets/werkzeug/issues/3146) | `False` | `True` | regression |
| [c07](c07/probe.py) | [pallets/werkzeug#3293](https://github.com/pallets/werkzeug/pull/3293) | [report](https://github.com/pallets/werkzeug/issues/3290) | `True` | `False` | confirmed |
| [c08](c08/probe.py) | [pyparsing/pyparsing#649](https://github.com/pyparsing/pyparsing/pull/649) | [report](https://github.com/pyparsing/pyparsing/issues/492) | `False` | `True` | confirmed |
| [c09](c09/probe.py) | [pyparsing/pyparsing#696](https://github.com/pyparsing/pyparsing/pull/696) | [report](https://github.com/pyparsing/pyparsing/issues/679) | `False` | `True` | confirmed |
| [c10](c10/probe.py) | [pytest-dev/pluggy#741](https://github.com/pytest-dev/pluggy/pull/741) | [report](https://github.com/pytest-dev/pluggy/issues/733) | `False` | `True` | confirmed |
| [c11](c11/probe.py) | [pytest-dev/pluggy#767](https://github.com/pytest-dev/pluggy/pull/767) | [report](https://github.com/pytest-dev/pluggy/issues/763) | `AttributeError` | `skipped` | inconclusive |
| [c12](c12/probe.py) | [python-babel/babel#1336](https://github.com/python-babel/babel/pull/1336) | [report](https://github.com/python-babel/babel/issues/1335) | `True` | `False` | confirmed |
| [c13](c13/probe.py) | [python-humanize/humanize#329](https://github.com/python-humanize/humanize/pull/329) | [report](https://github.com/python-humanize/humanize/issues/205) | `True` | `True` | passes_both |
| [c14](c14/probe.py) | [python-hyper/h11#109](https://github.com/python-hyper/h11/pull/109) | [report](https://github.com/python-hyper/h11/issues/92) | `'LocalProtocolError'` | `True` | confirmed |
| [c15](c15/probe.py) | [Python-Markdown/markdown#1659](https://github.com/Python-Markdown/markdown/pull/1659) | [report](https://github.com/python-markdown/markdown/issues/1657) | `False` | `True` | confirmed |
| [c16](c16/probe.py) | [Python-Markdown/markdown#1696](https://github.com/Python-Markdown/markdown/pull/1696) | [report](https://github.com/python-markdown/markdown/issues/1694) | `False` | `True` | confirmed |
| [c17](c17/probe.py) | [python-semver/python-semver#535](https://github.com/python-semver/python-semver/pull/535) | [report](https://github.com/python-semver/python-semver/issues/529) | `(1, 2, 3)` | `'IndexError'` | confirmed |
| [c18](c18/probe.py) | [yaml/pyyaml#497](https://github.com/yaml/pyyaml/pull/497) | [report](https://github.com/yaml/pyyaml/issues/168) | `'ValueError'` | `True` | confirmed |
| [c19](c19/probe.py) | [python-attrs/attrs#1509](https://github.com/python-attrs/attrs/pull/1509) | [report](https://github.com/python-attrs/attrs/issues/1479) | `False` | `True` | confirmed |
| [c20](c20/probe.py) | [python-attrs/attrs#1671](https://github.com/python-attrs/attrs/pull/1671) | [report](https://github.com/python-attrs/attrs/issues/1664) | `False` | `True` | confirmed |
