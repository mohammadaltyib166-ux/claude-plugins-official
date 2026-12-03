"""Build a "Mohammad"-style vertical intro video (1080x1920, 23 s) from a config and a portrait photo.

Usage:
  python3 build.py --config config.json --photo me.png --out intro.mp4 [--work DIR] [--preview]

--preview renders ~19 key frames into a contact sheet (<work>/sheet.jpg) instead of the full video.
Needs: python3 with opencv-python-headless + numpy, node with playwright, ffmpeg.
"""
import argparse, html, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)

REQUIRED = ['greeting', 'i_am', 'first_name', 'full_name', 'name_line1', 'name_line2', 'title', 'title_line1',
            'title_line2', 'years', 'years_num', 'years_word', 'years_sub', 'toggle_label', 'toggle_off',
            'toggle_on_a', 'toggle_on_b', 'list_verb', 'services', 'steps_label', 'steps', 'offer', 'badge',
            'services_line', 'services_short', 'cta', 'corner_br']
COLORS = {'accent': '#4361EE', 'bg': '#F0E0D0', 'dark': '#09090F'}

# Beat track: 120 BPM, timings match the 23 s scene map in the template.
AUDIO = ("0.8*(sin(2*PI*(45+130*exp(-30*mod(t,0.5)))*mod(t,0.5))*exp(-9*mod(t,0.5))*(between(t,5,10)+between(t,12.3,20.1))*0.9"
         "+(random(0)*2-1)*exp(-70*mod(t+0.25,0.5))*between(t,12.3,18.5)*0.22"
         "+(sin(2*PI*110*t)+0.7*sin(2*PI*164.81*t)+0.5*sin(2*PI*220*t))*0.07*min(1,t/1.5)*(1-0.6*between(t,10,11))*(1-clip((t-21.3)/1.7,0,1))"
         "+sin(2*PI*3200*mod(t-0.375,0.125))*exp(-180*mod(t-0.375,0.125))*between(t,0.375,1.875)*0.35"
         "+sin(2*PI*3200*mod(t-20.75,0.056))*exp(-200*mod(t-20.75,0.056))*between(t,20.75,22)*0.25"
         "+sin(2*PI*1800*(t-11.02))*exp(-90*(t-11.02))*gte(t,11.02)*0.7"
         "+sin(2*PI*900*(t-4.75))*exp(-25*(t-4.75))*gte(t,4.75)*0.4)")


def hex_rgba(h, a):
    h = h.lstrip('#')
    return f'rgba({int(h[0:2],16)},{int(h[2:4],16)},{int(h[4:6],16)},{a})'


def run(cmd, **kw):
    r = subprocess.run(cmd, **kw)
    if r.returncode:
        sys.exit(f'failed: {" ".join(cmd[:3])}...')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--config', required=True)
    ap.add_argument('--photo', required=True)
    ap.add_argument('--out', default='intro.mp4')
    ap.add_argument('--work', default=None)
    ap.add_argument('--music', default=None, help='optional audio file to use instead of the generated beat')
    ap.add_argument('--preview', action='store_true')
    a = ap.parse_args()

    cfg = json.load(open(a.config, encoding='utf-8'))
    missing = [k for k in REQUIRED if not cfg.get(k)]
    if missing:
        sys.exit(f'config is missing: {", ".join(missing)}')
    if len(cfg['services']) != 5:
        sys.exit('services must have exactly 5 items (the list scene is timed for 5 beats)')
    if len(cfg['steps']) != 4:
        sys.exit('steps must have exactly 4 items')

    work = os.path.abspath(a.work or os.path.splitext(os.path.abspath(a.out))[0] + '_work')
    os.makedirs(work, exist_ok=True)
    shutil.copytree(os.path.join(SKILL, 'assets', 'fonts'), os.path.join(work, 'fonts'), dirs_exist_ok=True)

    sil_json = os.path.join(work, 'sil.json')
    run([sys.executable, '-I', os.path.join(HERE, 'silhouette.py'), a.photo, sil_json, '--preview', os.path.join(work, 'silhouette.png')])
    sil = json.load(open(sil_json))

    colors = {k: cfg.get(k, v) for k, v in COLORS.items()}
    vals = {k: html.escape(str(v)) for k, v in cfg.items() if isinstance(v, str)}
    vals.update(colors)
    vals['accent_soft'] = hex_rgba(colors['accent'], .28)
    js = lambda v: json.dumps(v, ensure_ascii=False)
    vals.update(greeting_js=js(cfg['greeting']), cta_js=js(cfg['cta']), services_js=js(cfg['services']), steps_js=js(cfg['steps']))
    vals.update(sil_d=sil['d'], sil_w=str(sil['w']), sil_h=str(sil['h']), sil_n=str(sil['n']), sil_top=str(sil['top']), sil_hpx=str(sil['hpx']))

    page = open(os.path.join(SKILL, 'assets', 'template.html'), encoding='utf-8').read()
    for k, v in vals.items():
        page = page.replace('{{' + k + '}}', v)
    if '{{' in page:
        left = sorted(set(page[i + 2:page.index('}}', i)] for i in range(len(page)) if page.startswith('{{', i)))
        sys.exit(f'unfilled placeholders: {left}')
    html_path = os.path.join(work, 'page.html')
    open(html_path, 'w', encoding='utf-8').write(page)

    frames = os.path.join(work, 'frames')
    shutil.rmtree(frames, ignore_errors=True); os.makedirs(frames)
    run(['node', os.path.join(HERE, 'render.js'), html_path, frames, 'preview' if a.preview else 'full'])

    if a.preview:
        sheet = os.path.join(work, 'sheet.jpg')
        run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-pattern_type', 'glob', '-i', os.path.join(frames, 'f*.jpg'),
             '-vf', 'scale=216:-1,tile=10x2', '-frames:v', '1', sheet])
        print('preview:', sheet)
        return

    audio = a.music
    if not audio:
        audio = os.path.join(work, 'beat.wav')
        run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', f"aevalsrc=exprs='{AUDIO}':s=44100:d=23",
             '-af', 'alimiter=limit=0.9,afade=t=out:st=22.2:d=0.8', '-c:a', 'pcm_s16le', audio])
    run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-framerate', '30', '-i', os.path.join(frames, 'f%04d.jpg'),
         '-i', audio, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-b:a', '192k', '-t', '23', '-af', 'afade=t=out:st=22.2:d=0.8', '-movflags', '+faststart', a.out])
    print('video:', os.path.abspath(a.out))


if __name__ == '__main__':
    main()
