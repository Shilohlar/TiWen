"""Provider presets and privacy-preserving request handling for TiWen."""
import base64,io,json,os,re,secrets,tempfile,urllib.error,urllib.parse,urllib.request
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw

MANUAL='聊天助手（免密钥）'
CUSTOM='兼容接口'
PRESETS={
 '豆包':('https://ark.cn-beijing.volces.com/api/v3','doubao-seed-2-0-lite-260428','https://ark.volcengine.com/region:cn-beijing/apikey','火山方舟 · 北京。使用方舟 API Key，模型栏也可填已开通的 ep- 接入点 ID。'),
 '千问':('https://dashscope.aliyuncs.com/compatible-mode/v1','qwen3-vl-plus','https://help.aliyun.com/zh/model-studio/get-api-key','阿里云百炼 · 北京。请使用北京地域 API Key。专属域名可通过「兼容接口」配置。'),
 'DeepSeek':('https://api.deepseek.com','deepseek-flash','https://platform.deepseek.com/api_keys','DeepSeek 开放平台。识图请用 deepseek-flash。仅支持文本的模型可用于解答与出题。')
}
MODES=(MANUAL,*PRESETS,'离线扫描','Codex',CUSTOM)
API_MODES=(*PRESETS,CUSTOM)
provider={'mode':'Codex','url':'http://127.0.0.1:11434/v1','model':'','key':''}
class Cancelled(Exception):pass

def preferences(file):
    if not file.exists():return
    try:
        vals=json.loads(file.read_text('utf8'))
        if vals['mode'] not in MODES:return
        provider.update({k:str(vals.get(k) or '') for k in ('mode','url','model')},key='')
        if provider['mode'] in PRESETS:
            url,model,*_=PRESETS[provider['mode']]
            provider.update(url=url,model=provider['model'] or model)
    except (ValueError,TypeError,KeyError,OSError):pass

def check_cfg(cfg):
    name=cfg['mode']
    if name not in MODES:raise ValueError('请选择识题方式。')
    if name not in API_MODES:return
    if name in PRESETS:
        if cfg['url']!=PRESETS[name][0]:raise ValueError('服务地址不匹配，请重新选择服务。')
        if not cfg['key']:raise ValueError('请填入该平台的 API Key。只有聊天账号时请选择「聊天助手（免密钥）」。')
    if not cfg['model']:raise ValueError('请填写模型名称或已开通的接入点 ID。')
    url=cfg['url'].rstrip('/')
    u=urllib.parse.urlsplit(url)
    if not (u.scheme=='https' or (u.scheme=='http' and u.hostname in ('127.0.0.1','localhost','::1'))) or not u.hostname or u.username is not None or u.query or u.fragment or '\\' in url or re.search(r'\s',url):
        raise ValueError('请使用 HTTPS 接口根地址。本机可用 http://127.0.0.1:端口/v1。')
    if cfg['key'] and (not cfg['key'].isascii() or re.search(r'\s',cfg['key'])):raise ValueError('请检查密钥是否含空格或多余字符。')
    if cfg['key'] and any(cfg['key'] in cfg[n] for n in ('url','model')):raise ValueError('密钥只能填在 API Key 栏。')

def apply_cfg(cfg,file):
    check_cfg(cfg)
    file.write_text(json.dumps({k:cfg[k] for k in ('mode','model','url')},ensure_ascii=False),'utf8')
    provider.update(cfg)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):return None

def image_block(path):
    data=path.read_bytes()
    if len(data)>6_000_000:
        with Image.open(path) as im:
            im.thumbnail((2600,2600));b=io.BytesIO();im.convert('RGB').save(b,'JPEG',quality=92);data=b.getvalue()
    prefix='image/png' if data.startswith(b'\x89PNG') else 'image/jpeg'
    return {'type':'image_url','image_url':{'url':'data:'+prefix+';base64,'+base64.b64encode(data).decode('ascii')}}

def call_service(cfg,req,files=(),timeout=240):
    check_cfg(cfg)
    name=cfg['mode']
    if name not in API_MODES:raise ValueError('请先选择 API 服务。')
    url=cfg['url'].rstrip('/')
    if not url.endswith('/chat/completions'):url+='/chat/completions'
    if files and name=='DeepSeek' and cfg['model'] in ('deepseek-v4-pro','deepseek-reasoner'):
        raise ValueError('这个模型不支持图片，请改用 deepseek-flash。')
    content=([{'type':'text','text':req}]+[image_block(p) for p in files]) if files else req
    payload=dict(model=cfg['model'],messages=[{'role':'user','content':content}],stream=False)
    if name=='千问' and cfg['model']=='qwen3-vl-plus':payload['enable_thinking']=False
    if name=='DeepSeek' and cfg['model']=='deepseek-flash':payload['thinking']={'type':'disabled'}
    headers={'Content-Type':'application/json'}
    if cfg['key']:headers['Authorization']='Bearer '+cfg['key']
    request=urllib.request.Request(url,data=json.dumps(payload,ensure_ascii=False).encode('utf8'),headers=headers)
    try:
        with urllib.request.build_opener(NoRedirect).open(request,timeout=timeout) as resp:
            choice=json.load(resp)['choices'][0]
            if choice.get('finish_reason')=='length':raise RuntimeError('模型输出被截断，请减少题数或分批识别。')
            val=choice['message']['content']
            if isinstance(val,list):val=''.join(c.get('text','') for c in val if isinstance(c,dict))
            if not isinstance(val,str) or not val.strip():raise RuntimeError('模型没有返回文字，请检查模型能力或更换模型。')
            return val.strip()
    except urllib.error.HTTPError as e:
        reason={400:'请检查模型名称、图片支持和请求格式。',401:'API Key 无效或已过期，请核对所选平台和密钥。',402:'额度不足，请查看服务商的用量与余额。',403:'没有权限，请检查是否已开通对应模型和地域。',404:'找不到模型或接口，请核对模型名称、接入点和地域。',413:'图片过大，请先裁剪。',422:'请求格式不兼容，请核对模型的图像支持。',429:'请求受限，请稍后重试并检查剩余额度。'}.get(e.code,'服务暂不可用，请稍后重试。')
        raise ValueError(f'{name}（HTTP {e.code}）{reason}') from None
    except (TimeoutError,urllib.error.URLError,OSError):
        raise ValueError(name+' 连接失败，请检查网络、服务地址和系统时间，或稍后重试。') from None
    except (ValueError,TypeError,AttributeError,KeyError,IndexError):
        raise ValueError('服务返回格式不兼容，请使用支持 Chat Completions 的模型。') from None

def test_service(cfg,picture):
    if not picture:
        out=call_service(cfg,'只返回数字：16 加 7 等于多少？',timeout=60)
        if not re.search(r'(?<!\d)23(?!\d)',out):raise ValueError('已连通，但未返回预期测试答案，请核对模型。')
        return '文字测试通过，可以使用 AI 解答和相似题。'
    with tempfile.TemporaryDirectory() as td:
        code=str(1000+secrets.randbelow(9000))
        im=Image.new('RGB',(384,192),'white')
        ImageDraw.Draw(im).text((192,96),code,font=ImageFont.truetype('arial.ttf',84),anchor='mm',fill='black')
        f=Path(td)/'sample.png';im.save(f)
        val=call_service(cfg,'读取图中四位数字，只返回这四位数字。',[f],timeout=90)
        if code not in re.sub(r'\s','',val):raise ValueError('已连通，但未正确读出测试图片，请检查视觉模型。')
        return '图片测试通过，模型已读出随机测试图中的数字。'

def parsed(text):
    raw=text.strip()
    try:
        value=json.loads(raw[raw.index('{'):raw.rindex('}')+1])
        if not isinstance(value,dict):raise ValueError
    except (ValueError,TypeError,AttributeError):
        raise ValueError('未读到完整的 JSON 回复，请复制整个代码块，或让模型重新按要求生成。') from None
    if value.get('error'):raise ValueError(str(value['error'])[:300])
    return value

def other(request,file=None):
    files=file if isinstance(file,list) else ([file] if file else [])
    if provider['mode']==MANUAL:return provider['manual'](request,files)
    return call_service(provider.copy(),request,files)
