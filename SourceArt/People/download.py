"""Fetch the CC0 pedestrian sources for crowd.py and verify their checksums."""
import hashlib
from pathlib import Path
from urllib.request import urlopen

root=Path(__file__).parent
models={
    'sam':'relaxed-walk-sam-3d-person-animated-732f1206',
    'maya':'relaxed-walk-maya-3d-person-animated-2c6669a2',
    'harper':'relaxed-walk-harper-3d-person-animated-b504cbac',
    'jordan':'walk-carrying-briefcase-jordan-3d-person-animated-c805c97a',
    'harper-idle':'idle-standing-harper-3d-person-animated-ba9bc23f',
    'maya-idle':'idle-standing-maya-3d-person-animated-22b686d6',
    'sam-idle':'idle-standing-sam-3d-person-animated-1f9f1217',
}
checksums={
    'harper-idle':'d7a16f44a516a9fdb9ba2786fda94fd89a80c0b0b9d45e01e685ee36087958cc',
    'harper':'621d488b33dba0169f78c13b4c0b75c57e7e8f65cb733ccc3720b0b9f7801c26',
    'jordan':'b74fd05bb04cdfd2dad0a587dac828e269dc306ac07e57058712ef59871c6e12',
    'maya-idle':'0b69384998322247f09e86ce9303f2d3af62f5915dc9131512edf5de0f7a69fa',
    'maya':'3c22e60a599526d264f7cbb744e5bc1f6b1e93a79daade322942c49e7aac6ab3',
    'sam-idle':'bbce6e51c8f46ed9e0ed6312ed89ba7e4b03a8bf5374d4f307ca24325a2c7822',
    'sam':'fbf6558ff408b6c5d12c82a5aaa506e07ec796f963a9ac1d4b9c88a39b0fd429',
}
for key,slug in models.items():
    target=root/(key+'.glb')
    if target.exists():
        data=target.read_bytes()
    else:
        with urlopen('https://www.innerscene.com/api/library/'+slug+'/download',timeout=90) as response:
            data=response.read()
    if hashlib.sha256(data).hexdigest()!=checksums[key]:
        raise ValueError('Unexpected content for '+key)
    if not target.exists():
        target.write_bytes(data)
    print('Verified',target.name)
