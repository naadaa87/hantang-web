"""번체 원고(zh-hant)를 간체(zh-hans)로 옮기는 도구. 이 책에 쓰인 글자와 표현만 다룹니다."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))

PAIRS = """並并 個个 們们 來来 侶侣 價价 備备 傳传 傷伤 僅仅 儀仪 優优 兒儿 內内 兩两 別别 則则 剛刚 創创 動动 勞劳 務务 勝胜
區区 協协 卻却 參参 員员 問问 啟启 單单 嗎吗 嘩哗 嚇吓 嚐尝 國国 園园 圖图 團团 堅坚 報报 場场 塊块 壓压 夠够 妝妆 學学
寧宁 實实 寫写 將将 專专 尋寻 對对 導导 屬属 層层 嶺岭 嶽岳 巖岩 帳帐 帶带 幫帮 幾几 廣广 廳厅 張张 後后 從从 憶忆 應应
懷怀 戰战 戲戏 戶户 擁拥 擇择 擔担 據据 擴扩 攜携 攝摄 數数 斷断 於于 時时 暈晕 曆历 書书 會会 東东 條条 業业 樂乐 標标
樣样 樹树 橋桥 機机 橫横 檯台 櫃柜 歡欢 歷历 歸归 殼壳 氣气 氫氢 決决 沒没 沖冲 況况 淨净 淺浅 測测 湧涌 湯汤 準准 溫温
滲渗 滾滚 滿满 漁渔 漢汉 漸渐 濟济 灘滩 為为 無无 熱热 燈灯 燙烫 營营 爐炉 爭争 爾尔 獨独 獲获 獵猎 現现 環环 產产 畢毕
畫画 當当 療疗 癒愈 發发 眾众 矽硅 碼码 確确 礦矿 禮礼 祕秘 稅税 稱称 穩稳 窪洼 窮穷 筆笔 節节 簡简 籠笼 糧粮 紀纪 約约
納纳 紛纷 細细 紹绍 結结 絕绝 絡络 給给 統统 綁绑 經经 綜综 綱纲 網网 緊紧 線线 編编 練练 縫缝 總总 繞绕 續续 纜缆 羅罗
義义 習习 聖圣 聞闻 聯联 聲声 聽听 肅肃 腳脚 膚肤 臟脏 臺台 與与 興兴 舉举 舊旧 華华 萊莱 萬万 著着 蓋盖 蓮莲 蔥葱 薦荐
藥药 蘇苏 處处 虛虚 號号 補补 裡里 製制 複复 褲裤 襲袭 見见 規规 親亲 覺觉 覽览 觀观 訂订 計计 訊讯 記记 訪访 設设 許许
訴诉 註注 詞词 詢询 試试 話话 該该 詳详 認认 誕诞 語语 說说 誰谁 調调 請请 諮咨 識识 議议 護护 讀读 變变 豐丰 豬猪 負负
買买 費费 資资 賞赏 賦赋 質质 蹟迹 車车 軍军 較较 載载 輕轻 輝辉 輪轮 輸输 輿舆 轉转 辦办 辭辞 農农 這这 週周 進进 遊游
運运 過过 達达 遠远 適适 選选 遺遗 邊边 鄉乡 鄰邻 醫医 針针 鈉钠 鈣钙 錄录 錢钱 錯错 鍋锅 鍺锗 鎂镁 鐘钟 鐵铁 鑰钥 鑽钻
長长 門门 開开 閒闲 間间 閣阁 閱阅 關关 陰阴 陸陆 陽阳 隊队 際际 隨随 隻只 雖虽 雞鸡 離离 難难 雲云 電电 靈灵 靜静 韓韩
頁页 頂顶 項项 順顺 須须 頭头 頻频 題题 額额 顏颜 類类 顯显 風风 飛飞 飯饭 飲饮 飽饱 餅饼 養养 餓饿 餘余 館馆 馬马 駁驳
騰腾 驗验 驟骤 體体 髮发 鬆松 鬍胡 鬧闹 鬱郁 鮮鲜 鳥鸟 鶴鹤 鹹咸 鹼碱 鹽盐 麗丽 麼么 黃黄 點点 龍龙 龜龟 亞亚 乾干 側侧
掃扫 掛挂 換换 搶抢 猶犹 篩筛 葉叶 連连 呂吕 宮宫 島岛 崗岗 師师 愛爱 慣惯 慶庆 楓枫 減减 種种 脫脱 疊叠 雙双 黨党 歲岁
劃划 處处 盤盘 廟庙 證证 屆届 圍围 奪夺 壞坏 夢梦 殺杀 煙烟 範范 謝谢 誤误 賓宾 軟软 輛辆 臉脸 緩缓 繩绳 罰罚 莊庄 衛卫
貓猫 寢寝 嶼屿 帥帅 廁厕 彈弹 徵征 憑凭 拋抛 斂敛 曉晓 歐欧 濕湿 犧牺 獻献 瑩莹 竄窜 艙舱 紐纽 濱滨 灣湾 澤泽 偵侦 齊齐
樓楼 壯壮 嶄崭 礎础 鏡镜 竅窍 屜屉 頸颈 腦脑 蠶蚕 傘伞 槍枪 錦锦 綠绿 紅红 藍蓝 銀银 銅铜 紙纸 範范 戀恋 憂忧 嘗尝 陣阵
漲涨 撐撑 擠挤 擺摆 擾扰 搖摇 擊击 穌稣 鑑鉴 鎮镇 醬酱 饅馒 鴨鸭 魚鱼 鮑鲍 貝贝 蝦虾 蠔蚝 飼饲 飢饥 墊垫 樸朴 籤签 構构 還还"""

M = {}
for tok in PAIRS.split():
    if len(tok) == 2:
        M[tok[0]] = tok[1]

# 표현 차이(대만식 → 대륙식). 글자 변환 전에 적용합니다.
PHRASES = [
    ('計程車', '出租车'), ('公車', '公交车'), ('資訊', '信息'), ('汗蒸幕', '汗蒸房'), ('刺青', '纹身'),
    ('社群', '社区'), ('熄燈', '停业'), ('盥洗用品', '洗漱用品'), ('髮圈', '发绳'), ('連假', '小长假'),
    ('品質標章', '质量标志'), ('錄影', '录像'), ('影片', '视频'), ('網站', '网站'), ('訂票App', '订票App'),
    ('三溫暖', '桑拿'), ('甜米露（食醯）', '甜米露（食醯）'), ('公寓式酒店', '公寓式酒店'),
    ('捷運', '地铁'), ('旅客', '游客'), ('飯店', '酒店'), ('巴士', '大巴'), ('高速大巴', '高速大巴'),
    ('市外大巴', '长途大巴'), ('客運站', '客运站'), ('App', 'App'),
]


def conv(s):
    for a, b in PHRASES:
        s = s.replace(a, b)
    return ''.join(M.get(c, c) for c in s)


def main():
    src = os.path.join(HERE, 'src', 'zh-hant'); dst = os.path.join(HERE, 'src', 'zh-hans')
    os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(src)):
        t = open(os.path.join(src, f), encoding='utf-8').read()
        t = conv(t).replace('/zh-hant/', '/zh-hans/')
        open(os.path.join(dst, f), 'w', encoding='utf-8').write(t)
    L = json.load(open(os.path.join(HERE, 'i18n', 'zh-hant.json'), encoding='utf-8'))
    s = conv(json.dumps(L, ensure_ascii=False))
    L2 = json.loads(s)
    L2.update({'lang': 'zh-hans', 'html_lang': 'zh-Hans', 'file': 'hantang-korea-hot-spring-guidebook-zh-hans',
               'font_body': "'Noto Sans CJK SC', 'Pretendard', sans-serif", 'font_head': "'Noto Serif CJK SC', serif",
               'font_fig': "'Noto Sans CJK SC', Pretendard, sans-serif", 'docx_font': 'Microsoft YaHei',
               'docx_font_head': 'Microsoft YaHei', 'u_man': '万'})
    json.dump(L2, open(os.path.join(HERE, 'i18n', 'zh-hans.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
