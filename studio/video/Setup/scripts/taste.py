"""Editable taste recommendations plus basic timing validation; creator direction owns the look."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse
import json
from pathlib import Path

SETUP=Path(__file__).resolve().parents[1]

def policy(root=None):
 p=Path(root)/'Setup/references/taste-defaults.json' if root else SETUP/'references/taste-defaults.json'
 return json.loads(p.read_text(encoding='utf-8'))

def check(config,root=None):
 p=policy(root);d=config.get('design',{})
 enabled=p.get('enabled',True) and config.get('taste_enabled') is not False and d.get('taste_enabled') is not False
 recommendations=[]
 exceptions={x.get('rule'):x for x in d.get('taste_exceptions',[]) if x.get('creator_direction','').strip() and x.get('reason','').strip()}
 if enabled:
  for item in d.get('decorations',[]):
   rule=item if isinstance(item,str) else item.get('kind')
   if rule in p.get('avoid_by_default',p.get('reject_by_default',[])) and rule not in exceptions:
    recommendations.append('Consider whether '+rule+' serves this content and the creator style. This is an editable starting recommendation, not a build restriction.')
 for event in d.get('effects',[]):
  if not event.get('purpose','').strip():raise ValueError('Every selected effect needs a concrete purpose in the existing recipe.')
  if float(event.get('end',0))<=float(event.get('start',0)):raise ValueError('Effect interval must have positive duration.')
 return {'mechanical':'pass','policy_version':p['version'],'taste_guidance_enabled':bool(enabled),'recommendations':recommendations,'visual_acceptance':'pending actual encoded review'}

def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('recipe',type=Path);args=a.parse_args()
 print(json.dumps(check(json.loads(args.recipe.read_text(encoding='utf-8'))),indent=2))
if __name__=='__main__':main()
