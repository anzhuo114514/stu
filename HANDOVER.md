# 浜ゆ帴鏂囨。 鈥斺€?绱犱笘 LoRA / 鐢熷浘宸ヤ綔鍙?
鍐欎簬 2026-12-13 涓婂崍銆傚矚鎶婃椿鍎夸氦鍑哄幓浜嗭紝鎺ユ墜鐨勪汉浠庤繖閲屽紑濮嬭銆?鎵€鏈変笢瑗块兘鍦ㄦ闈?`lan-project\` 杩欎竴涓枃浠跺す閲屻€?
---

## 涓€銆佹枃浠跺す閲屾槸浠€涔?
```
lan-project\
鈹溾攢 lan-browser-bridge\        鏍稿績锛欵dge 鎵╁睍 + 鏈湴 CDP 妗ワ紙鎺у埗娴忚鍣ㄨ嚜鍔ㄥ寲鐨勫叏閮ㄥ伐鍏凤級
鈹? 鈹溾攢 ext\                    Edge 鎵╁睍 v2.0.0锛堥渶鍦?edge://extensions 鎵嬪姩銆屽姞杞借В鍘嬬缉銆嶏級
鈹? 鈹溾攢 bridge\server.js        鏈湴妗ワ紝**绔彛 8788**锛?787 浼氳 DSH 鑷繁鎶㈠崰锛?鈹? 鈹溾攢 tools\                  鍏ㄩ儴杩滅▼鎵ц鑴氭湰锛堣涓嬶級
鈹? 鈹溾攢 assets\                 閰嶆柟銆佹ā鍨嬫竻鍗曘€佽鑹叉爣绛惧簱銆佽俯鍧戣褰?鈹? 鈹溾攢 shots\                  鏈湴瀛樼殑鍏ㄩ儴鎴愬浘涓庡疄楠岀綉鏍?鈹? 鈹斺攢 .tmp\                   涓存椂鐗╋細璁粌绱犳潗鎴愬搧锛坱rain_final\锛夈€乸ixiv 涓嬭浇缂撳瓨
鈹溾攢 stu-sync\                  GitHub 涓浆浠撶殑鏈湴鍓湰锛坓ithub.com/anzhuo114514/stu锛?鈹溾攢 animagine-xl-4.0\          12 涓簳妯℃í璇勭殑鎴愬浘锛?1~09 缂栧彿锛屾枃浠跺悕鏍囦簡妯″瀷锛?鈹溾攢 鍙傝€冨浘\                    宀氱粰鐨勭礌涓栧弬鑰冨浘锛坧ixiv 鍘熷浘锛宲0~p7 绛夛級
鈹斺攢 lan-bridge-backup-20261212-2207.tar.gz   2026-12-12 鐨勫伐绋嬪浠斤紙191M锛?```

**涓や唤蹇呰鏂囨。**锛堥兘鍦?`lan-browser-bridge\assets\`锛夛細
- `soyo-lora-validation.md` 鈥斺€?LoRA 楠岃瘉瀹屾暣缁撹銆佹帹鑽愬弬鏁般€佹牎鏈嶄慨澶嶉厤鏂?- `amd-pod-lifecycle.md` 鈥斺€?鏈哄櫒 1 灏忔椂瀵垮懡涓嬬殑寮€鏈哄櫒/鎺ュ鍣?鏃堕棿棰勭畻/鏁呴殰妯″紡

## 浜屻€丟itHub 鍑嵁锛堟帴鎵嬪繀璇伙級

- 浠撳簱锛歚https://github.com/anzhuo114514/stu`锛坢ain 鍒嗘敮锛屾渶鏂?commit `db33c54`锛?- PAT锛歚<PAT 已移除，见本地 HANDOVER.md>` 鈥斺€?宀氫笓鐢紝clone/push/Release 閮界敤瀹?- 娉ㄦ剰锛?*push 鏃跺鏋滀唬鐞嗕笉濂界敤锛岃蛋 `git -c http.proxy=socks5://127.0.0.1:10808 push origin HEAD`**
- 鑴氭湰閲屼笉瑕佸啓鏄庢枃 token锛圙itHub Push Protection 浼氭嫤锛夛紝鐢ㄧ幆澧冨彉閲?`GH_TOK`
- Release `soyo-lora-v1`锛氬凡瀛?`soyo_kohaku_v1-step00001600.safetensors` 鍜?`-1200`锛堝悇 456M锛?  鈥斺€?璁粌鍑虹殑绱犱笘 LoRA 鎴愬搧锛屼簯绔敮涓€鍓湰

## 涓夈€佽繙绋嬫満鍣ㄦ€庝箞鎺?
鏈哄櫒鍦?AMD AI Notebooks锛坔ttps://notebooks.amd.com 锛夈€?*姣忓彴鏈哄櫒鍙湁 1 灏忔椂瀵垮懡**锛?鍒扮偣閿€姣併€佺鐩樺叏涓紝鍏ㄩ儴娴佺▼蹇呴』鑷姩鍖栥€傝缁嗘祦绋嬭 `assets/amd-pod-lifecycle.md`銆?
### 寮€鏈哄櫒锛堝凡鍏ㄩ儴鑴氭湰鍖栵紝涓嶇敤鎵嬪伐鐐癸級

```powershell
# 1. 鍦?notebooks.amd.com 椤甸潰閲屽彂 /launch锛堝彧鏈夋暀绋嬮暅鍍忓惈 ComfyUI锛?node tools\cdp.js <tabId> tools\amd_launch_comfy.js x 40000
#    鈫?杩斿洖甯??token= 鐨?pod URL锛宼oken 璁颁笅鏉?
# 2. 娉ㄥ叆 token 鐗?kernel 閫氶亾锛坈ookie 澶辨晥涔熻兘鐢級
node tools\cdp.js <tabId> tools\nb-inject4.js "<token>" 60000

# 3. 瀹瑰櫒鍐呬竴閿鐜锛堜緷璧?+ 3 涓ā鍨?+ 璧?ComfyUI 鍒?8189锛?node tools\nb-run.js <tabId> tools/pod_setup.py 900 600000
```

**涓嶈鐐?`/oneclick` 閲岀殑 Launch**鈥斺€旈偅浜?FLUX/LLM 妯℃澘浼氳捣 pod 浣?*涓嶅惈 ComfyUI**銆?鍙湁鏁欑▼ `Text-to-Video with ComfyUI (API Mode)` 鐨勯暅鍍忔湁銆?
### 妗ョ殑绔彛锛堥噸瑕佸彉鏇达級

**8787 浼氳 DSH 鑷繁鍗犵敤**锛堥噸鍚悗鎶㈠崰锛夛紝鎵╁睍宸叉敼鎴愯嚜鍔ㄨ疆鎹?8787鈫?788鈫?789鈫?790锛?`tools/cdp.js` 涔熸敼鎴愯嚜鍔ㄦ帰娴嬨€傝捣妗ョ敤锛?
```powershell
$env:LAN_BRIDGE_PORT="8788"; cd lan-browser-bridge\bridge; node server.js
```

濡傛灉鎵╁睍杩炰笉涓婏紝鍘?`edge://extensions` 鐐逛竴娆°€岄噸鏂板姞杞姐€嶁€斺€擲ervice Worker 涓嶄細鑷繁閲嶈鏂囦欢銆?
### 鎺у埗閫氶亾锛堟湰鍦?鈫?娴忚鍣?鈫?Jupyter kernel 鈫?鏈哄櫒 shell锛?
1. 鍙屽嚮 `lan-browser-bridge\start-bridge.bat`锛堢鍙?8787锛?2. Edge 鐨勬墿灞曢潰鏉胯寮€鐫€涓€涓?pixiv/Jupyter 鏍囩椤碉紙鎵╁睍閫氳繃 CDP 闄勫姞锛?3. `node tools\nb-inject2.js <tabId> x 40000` 娉ㄥ叆 kernel 閫氶亾锛堣嚜鍔ㄥ缓 kernel锛?4. `node tools\nb-run.js <tabId> tools/xxx.py 90 80000` 鍦ㄦ満鍣ㄤ笂璺戜换鎰?Python锛宻tdout 杩斿洖

璇昏緭鍑虹ず渚嬶細`node tools/nb-run.js <tabId> tools/q_env2.py 90 80000`锛堟煡妯″瀷娓呭崟锛夈€?`<tabId>` 鐢?`curl http://127.0.0.1:8787/tabs` 鏌ャ€?
### 澶ф枃浠朵紶杈擄紙閲嶈鏁欒锛?
- **涓婁紶**锛歚MSYS_NO_PATHCONV=1 node tools/upload_via_kernel.js <tabId> 鏈湴鐩綍 /workload/...`锛圙it Bash 蹇呴』鍔?MSYS_NO_PATHCONV锛屽惁鍒欒矾寰勮杞垚 PortableGit\workload锛?- **涓嬭浇**锛氭満鍣?`curl -sL` 鎺ㄥ埌 GitHub Release锛坄tools/gh_release_up.py`锛宼oken 璧?GH_TOK 鐜鍙橀噺锛夛紝鏈湴鍐嶄粠 Release 鎷夈€傚崟鏂囦欢涓婇檺 2G
- 涓嶈鐢?Jupyter contents API 閫愭枃浠?PUT锛堜細 502 鎵撳穿瀹瑰櫒锛夛紱鏈満 curl 鎷夸笉鍒?HttpOnly cookie锛岀洿杩炰笅杞借蛋涓嶉€?
## 鍥涖€佸綋鍓嶈繘搴︿笌涓嬩竴姝?
### 宸插畬鎴?1. **绱犱笘 LoRA v1 璁粌瀹屾垚**锛歬ohaku-xl-epsilon-rev2 搴曟ā锛?9 寮?pixiv 鍗曚汉鍥撅紙`stu-sync/assets/train-data-soyo/`锛夛紝dim 64 / alpha 32 / lr 1e-4 / AdamW / bf16 / 1600 姝ワ紝loss 0.108锛岀敤鏃?28 鍒嗛挓銆傛垚鍝佸湪 Release銆傝缁冮厤缃叏鏂囷細`assets/soyo-lora-train-v1.md`
2. **妯″瀷妯瘎**锛?2 涓簳妯″叏閮ㄨ窇杩囧鐓э紙鎴愬浘鍦?`animagine-xl-4.0\`锛夛紝鐩墠 SDXL 绯绘帓搴忥細kohaku-epsilon > ntr-mix > animagine > prefect
3. **exhentai 鎯呮姤**锛氬洓涓敾寤婁綔鑰咃紙NewtypeWaifu / NovemberRain / UNIUNIAI锛夊叏閮ㄦ槸 **NovelAI 4.x 绯?*锛?32脳1216 鏍囧織灏哄锛夛紝鍏冩暟鎹叏琚墺銆?*UNIUNIAI 鐨?H@H 鐩撮摼甯?xres=org 鍙嬁鍘熷昂瀵?JPG**锛?5p 绱犱笘 + 59p 鐖遍煶涓ゅ寘娌℃墥锛屾槸鐜版垚鐨勮缁冪礌鏉愬閲?4. Jupyter 姹夊寲銆乼tyd 缃戦〉缁堢锛坄/proxy/7681/`锛夈€佽鑹叉爣绛惧簱锛坄assets/band-characters.md`锛屼簲浣?30 浜猴級

### 寰呭姙锛堟寜浼樺厛绾э級
1. ~~**楠岃瘉 LoRA**~~ 鈫?**宸插畬鎴愶紝缁撹瑙?`assets/soyo-lora-validation.md`**
   鎺ㄨ崘寮哄害 **0.65**銆?*鏍℃湇鍙樼背鑹插紑琛殑鏍瑰洜鏄牎鏈嶈瘝娌″姞鏉冿紝涓嶆槸璐熼潰璇嶃€佷篃涓嶆槸寮哄害**
   鈥斺€?脳2 瀵圭収锛圥1鈥揚4锛夎瘉鏄庡紑琛礋闈㈣瘝瀹屽叏鏃犳晥锛宍(grey blazer:1.5)` 鎵嶇鐢ㄣ€?   鍨傜溂鏍囩鐢?Danbooru 姝ｇ粺 `tareme`銆傚叚鍦烘櫙韬唤鍏ㄧǔ銆俶odel/clip 瑙ｈ€︽祴杩囷紝璋?clip 鏃犵敤銆?2. **鍔犺缁冪礌鏉?*锛氱洏涓婂凡鏈?73 寮犵礌涓栧€欓€夈€?1 寮犲凡涓嬭浇锛屼絾**鍙湁 5 寮犲鏍艰ˉ杩涜缁冮泦**
   锛堝叾浣欐槸澶氳鑹?鑴歌閬?鐢婚璺戝亸/NSFW锛夛紝瀛橀噺鏈€澶氬噾鍒?24 寮犮€傝 40 寮犲繀椤诲紩鏂扮礌鏉愶細
   pixiv 瑙掕壊椤?`/tags/nagasaki%20soyo/artworks`锛屾垨 exhentai UNIUNIAI 涓ゅ寘
   锛圚@H 鐩撮摼甯?`keystamp` 浼氳繃鏈燂紝瑕佸洖鐢诲粖椤甸噸鏂扮敓鎴愶級銆?   **浣嗗厛鎯虫竻妤氳涓嶈鎵?*鈥斺€攙1 鐢?19 寮犲凡澶熸棩甯稿嚭鍥撅紝鎵╄鍙銆屽噺灏戝彂鑹叉紓绉汇€嶅拰銆宒im 128銆嶆湁鎰忎箟锛?   濉炰綆璐ㄥ浘鍙嶈€屾薄鏌撹鑹茬壒寰併€?3. **澶嶅埗绠＄嚎鍒板叾浠栬鑹?*锛氱埍闊?鐏?娉㈠鍚屾硶閲嶈窇锛宍band-characters.md` 閲屾湁鏍囩
4. **鐢婚**锛歚assets/style-notes.md` 鏈夊畬鏁撮厤鏂癸紙NAI 鐢诲笀涓?feipin_zhanshi+sincos銆佽壊娓╄瘝绂佸繉銆乂AE 鍋忚壊鍧戯級

## 浜斻€佽俯杩囩殑鍧戯紙鍏ㄩ儴澶嶇幇杩囷紝鍒啀韪╋級

1. **AdamW8bit 鍦ㄨ繖鍙版満鍣ㄤ笂宕╁鍣?*锛坆itsandbytes/ROCm锛夛紝蹇呴』鐢ㄦ櫘閫?AdamW锛沗start_train.py` 閲屽唴宓屼簡涓€浠借缁冭剼鏈紝鏀瑰弬鏁拌鍜?`train_soyo.sh` 鍚屾
2. **鍏ㄥ眬鑹叉俯璇嶅繀宕?*锛歚backlight/warm lamp/overcast` 浼氳鏁村浘鏌撴垚鍗曡壊锛屽彧鑳界敤 `neutral lighting / correct exposure`
3. **澶栨寕 sdxl_vae 蹇呴』鎸?*锛氬簳妯¤嚜甯?VAE 浼氭暣鐗囬噾榛?4. **宕╂簝鍓嶅厗**锛氳繛缁ぇ璇锋眰鍚?Jupyter 502 = 瀹瑰櫒鍚庣鎸傦紝鍙兘鎹㈠鍣紝涓€鍒囬潬 GitHub 閲嶅缓
5. gpt-6.1 API锛坄api.xingchiapi.com`锛屽瘑閽ュ湪 `tools/llm.js`锛夊彧鑳借蛋 `/v1/responses` + 浼 `codex_cli_rs` UA锛屽搷搴斿彇 `output_text`
6. 妯″瀷鏉冮噸鍦ㄦ姠 CLIP 鐨?77 token锛氭瀯鍥捐瘝涓€澶氭湇瑁呰瘝灏辫鎸ゆ帀锛岄噸瑕佹爣绛惧姞鏉冮噸鎴栬€呭垎娈电紪鐮?
## 鍏€侀厤鏂瑰彲鐩存帴鐢紙宸叉寜 2脳2 瀵圭収瀹為獙瀹氭锛屾浛鎹㈡棫鐗堬級

```
LoRA 寮哄害锛?.65 / 0.65锛坢odel / clip锛夆€斺€?1.0 浼氳繃鎷熷悎锛岃皟 clip 瀵规牎鏈嶆棤鏁?
姝ｉ潰锛歯agasaki soyo, 1girl, solo, long hair, wavy hair, (brown hair:1.45),
      blue eyes, (tareme:1.2), parted bangs, round face, short chin,
      [鏈嶈], [鍦烘櫙],
      fine lineart, flat coloring, soft gradient shading, layered iris gradient,
      detailed eyes, banded hair highlights, natural skin tone,
      neutral lighting, even lighting, (correct exposure:1.2)

璐熼潰锛?worst quality, low quality:1.4), lowres, bad anatomy, bad hands, extra digits,
      missing fingers, watermark, signature, text, jpeg artifacts, oversaturated,
      plastic skin, 3d, cgi, (global color cast:1.4), (monochrome:1.3),
      (overexposed:1.5), tinted skin, (deformed face:1.2), cross-eyed, old, mature female,
      (blonde hair:1.2), (light brown hair:1.3), pale hair, ash blonde, (washed out colors:1.2)

鏍℃湇涓撶敤姝ｉ潰锛堢┛鏍℃湇鏃舵浛鎹?[鏈嶈]锛?*鏉冮噸鏄叧閿?*锛夛細
      (haneoka girls' high school uniform:1.5), (grey blazer:1.5), white shirt,
      (red necktie:1.35), navy pleated skirt, gold buttons

鍙傛暟锛歟uler_ancestral / karras / cfg 5.5 / 28 姝?/ clip skip 2 / 鎸?sdxl_vae
```

涓夊鍏抽敭淇锛堟棫閰嶆柟閮芥槸閿欑殑锛夛細
- `blue drooping eyes` 鈫?`tareme`锛圖anbooru 姝ｇ粺鍨傜溂鏍囩锛?9890 甯栵紱鏃у啓娉曟ā鍨嬩笉璁わ級
- 鏍℃湇璇?*蹇呴』鍔犳潈鍒?1.5**锛屼笉鐒?LoRA 瀛﹀埌鐨勭背鑹插紑琛細鐩栬繃 `grey blazer`
- 璐熼潰璇嶉噷**鍒姞** `(beige cardigan:1.3)` 閭ｄ覆锛孉/B 瀹炴祴闆舵晥鏋滐紝鐧藉崰 token

