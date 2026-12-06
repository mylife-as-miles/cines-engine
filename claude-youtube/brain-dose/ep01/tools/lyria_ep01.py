#!/usr/bin/env python3
"""Lyria 3.5 takes for the Ep01 pilot: pop-test/tools/lyria.py (imported, not copied) on this folder's plan.

    python3 tools/lyria_ep01.py [--only E1,E2] [--dry-run]     (run from claude-youtube/brain-dose/ep01)

Reads audio/score_plan.json; writes audio/score/<id>.mp3 and <id>.json; counts every request in audio/score/requests.json
against the plan's budget_requests (3 for the pilot). The key is the environment's network secret, never seen here.
"""
import os, sys

EP01 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.normpath(os.path.join(EP01, '..', '..', 'pop-test', 'tools')))
import lyria   # noqa: E402

lyria.ROOT = EP01
lyria.D = os.path.join(EP01, 'audio', 'score')
lyria.LEDGER = os.path.join(lyria.D, 'requests.json')

if __name__ == '__main__':
    lyria.main()
