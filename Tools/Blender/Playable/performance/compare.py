"""Generate a small CSV with comparable benchmark and memory metrics."""
import argparse
import csv
import json
from pathlib import Path

MIB=1024**2
def metrics(case):
    return [
        case['fps'],case['low_1pct'],case['frame_ms']['p95'],
        case['js_draw_ms'],case['gl_draw_calls'],case['gl_triangles'],
        case['buffer_bytes_max']/MIB,
        sum(p['rss_bytes_end'] or 0 for p in case['processes'].values())/MIB,
        case['processes'].get('GPU',{}).get('cpu_pct'),case['frames'],case['pendingAtEnd'],
    ]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before',type=Path)
    parser.add_argument('after',type=Path)
    parser.add_argument('csv',type=Path)
    args=parser.parse_args()
    before,after=(json.loads(p.read_text(encoding='utf-8')) for p in (args.before,args.after))
    assert before['viewport']==after['viewport'] and before['renderer']==after['renderer'] and before['browser']==after['browser']
    assert before['cases'].keys()==after['cases'].keys()
    with args.csv.open('w',newline='',encoding='utf-8') as out:
        writer=csv.writer(out)
        writer.writerow(['scene','variant','FPS','1pct_low_FPS','p95_frame_ms','JS_draw_ms','draw_calls','triangles',
                         'tracked_GL_buffers_MiB_peak','browser_renderer_GPU_RSS_MiB','GPU_process_CPU_pct','frames','pending_end'])
        for scene in before['cases']:
            for label,data in [('V094',before),('Performance',after)]:
                case=data['cases'][scene]
                other=(after if label=='V094' else before)['cases'][scene]
                assert case['raster']==other['raster'],scene
                writer.writerow([scene,label,*[f'{x:.3f}' if isinstance(x,float) else x for x in metrics(case)]])

if __name__=='__main__':
    main()
