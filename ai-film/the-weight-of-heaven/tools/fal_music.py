#!/usr/bin/env python3
"""Run one music generation on fal.ai through its queue, then save the piece and a job record.

    python3 tools/fal_music.py --name THEME_demo1 --prompt prompts/score/THEME_demo1.txt

The model is Google's Lyria 3 Pro as fal hosts it (`fal-ai/lyria3/pro`): the family that made the film's song. Its
inputs, read from fal's own schema on 28 November 2026, are a prompt of up to 5,000 characters and nothing else that
matters here (no length, no seed, no negative prompt; an optional image for mood, not used). It returns an MP3 and, if
anything was sung, the words. fal lists it at $0.08 a piece.

The fal key is never read here: the session's network proxy adds it to requests to queue.fal.run.
Writes audio/score/<name>.mp3, out/jobs/<name>.json and prompts/score/<name>_job.json (the record kept in the repository).
"""
import argparse, json, os, sys, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import fal_run                                                              # its queue calls; its main() is not run

PRICE = {'fal-ai/lyria3/pro': 0.08}                                         # fal's listed price for one piece


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--name', required=True)
    a.add_argument('--prompt', required=True, help='a text file holding the prompt')
    a.add_argument('--endpoint', default='fal-ai/lyria3/pro')
    o = a.parse_args()
    prompt = open(os.path.join(HERE, o.prompt)).read().strip()
    assert len(prompt) <= 5000, len(prompt)
    out = os.path.join(HERE, 'audio', 'score', f'{o.name}.mp3')
    if os.path.exists(out):
        sys.exit(f'{out} exists: one take per generation; choose another name on purpose')
    os.makedirs(os.path.join(HERE, 'out', 'jobs'), exist_ok=True)
    rec = {'name': o.name, 'endpoint': o.endpoint, 'prompt_file': o.prompt, 'prompt_chars': len(prompt), 'estimated_cost_usd': PRICE.get(o.endpoint),
           'submitted': time.strftime('%Y-%m-%d %H:%M:%S'), 'record': os.path.join(HERE, 'out', 'jobs', f'{o.name}.json'), 'out': out}
    sub = fal_run.call('POST', f'{fal_run.QUEUE}/{o.endpoint}', {'prompt': prompt})
    rec.update(request_id=sub.get('request_id'), status_url=sub.get('status_url'), response_url=sub.get('response_url'))
    fal_run.save(rec)
    print(f"submitted {o.name}: request {rec['request_id']}  (listed ${rec['estimated_cost_usd']})", flush=True)
    res = fal_run.wait(rec)
    url = (res.get('audio') or {}).get('url')
    rec.update(result={k: v for k, v in res.items() if k != 'audio'}, audio_url=url, completed=time.strftime('%Y-%m-%d %H:%M:%S'))
    fal_run.save(rec)
    if not url:
        sys.exit('No audio in the result: ' + json.dumps(res)[:2000])
    fal_run.download(url, out)
    kept = {k: rec[k] for k in ('name', 'endpoint', 'prompt_file', 'prompt_chars', 'estimated_cost_usd', 'submitted', 'completed', 'request_id')}
    kept['words_returned'] = res.get('lyrics')                              # anything here means something was sung
    json.dump(kept, open(os.path.join(HERE, 'prompts', 'score', f'{o.name}_job.json'), 'w'), indent=2)
    print(f"saved {os.path.relpath(out, HERE)}  words returned: {res.get('lyrics')!r}")


if __name__ == '__main__':
    main()
