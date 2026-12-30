/**
 * 网易云音乐「My Favorite」数据契约（由 GitHub Actions 自动同步生成）
 *
 * 字段规范：
 * - synced:     boolean，true 表示已由同步脚本写入真实数据
 * - updatedAt:  string，最近同步时间戳（YYYY-MM-DD HH:mm UTC+8）
 * - profile:    { uid: string, nickname: string }
 * - recent:     最多 6 条 Track（最近听过）
 * - topSongs:   最多 6 条 RankedTrack（听歌排行，含 playCount 与 (0, 1] 单调非递增 score）
 * - daily:      最多 6 条 DailyTrack（每日推荐，含推荐理由 reason）
 * - wall:       最多 15 条 WallTrack（唱片墙展示）
 * - topArtists: 最多 4 条 ArtistStat（常听音乐人统计）
 * - styles:     4 条 StyleStat（分布占比，pct 之和为 100）
 */
window.SITE_MUSIC = {
  "synced": true,
  "updatedAt": "2026-12-30 10:23",
  "profile": {
    "uid": "1957735033",
    "nickname": "233wr"
  },
  "recent": [
    {
      "id": "2154461061",
      "name": "Ether Drive",
      "artist": "crayvxn",
      "album": "Ether Drive",
      "duration": "3:51",
      "cover": "https://p4.music.126.net/_-IK7Vj1NekBTcf5M5z_lg==/109951170952677146.jpg?param=240y240",
      "glow": "rgba(168, 85, 247, 0.34)",
      "url": "https://music.163.com/#/song?id=2154461061"
    },
    {
      "id": "3451517456",
      "name": "別解",
      "artist": "藍月なくる",
      "album": "別解",
      "duration": "3:26",
      "cover": "https://p3.music.126.net/NRn0HCjU6KydFKjU4f18dA==/109951174139832453.jpg?param=240y240",
      "glow": "rgba(236, 72, 153, 0.34)",
      "url": "https://music.163.com/#/song?id=3451517456"
    },
    {
      "id": "3451970037",
      "name": "Melodiniq (long)",
      "artist": "onoken / owl＊tree",
      "album": "Melodiniq Artcodex",
      "duration": "4:15",
      "cover": "https://p4.music.126.net/kBtxLyGenmG6AtUvBL5SLQ==/109951174144852063.jpg?param=240y240",
      "glow": "rgba(6, 182, 212, 0.34)",
      "url": "https://music.163.com/#/song?id=3451970037"
    },
    {
      "id": "3451970034",
      "name": "絵空の月 (feat. Sennzai) [vocal ver.]",
      "artist": "onoken / Sennzai",
      "album": "Melodiniq Artcodex",
      "duration": "4:08",
      "cover": "https://p4.music.126.net/kBtxLyGenmG6AtUvBL5SLQ==/109951174144852063.jpg?param=240y240",
      "glow": "rgba(245, 158, 11, 0.34)",
      "url": "https://music.163.com/#/song?id=3451970034"
    },
    {
      "id": "2154460247",
      "name": "Perpetual Reflection (Radianth ether Remix)",
      "artist": "crayvxn / Radianth",
      "album": "Ether Drive",
      "duration": "7:09",
      "cover": "https://p3.music.126.net/_-IK7Vj1NekBTcf5M5z_lg==/109951170952677146.jpg?param=240y240",
      "glow": "rgba(139, 92, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=2154460247"
    },
    {
      "id": "3342981041",
      "name": "铁花飞",
      "artist": "Mili / 塞壬唱片-MSR",
      "album": "铁花飞",
      "duration": "4:02",
      "cover": "https://p3.music.126.net/rs9Ym-GZsrLXh1WgPpMPDw==/109951172642955222.jpg?param=240y240",
      "glow": "rgba(236, 72, 153, 0.34)",
      "url": "https://music.163.com/#/song?id=3342981041"
    }
  ],
  "topSongs": [
    {
      "id": "1446577055",
      "name": "On The West Coastline",
      "artist": "Dirty Androids / ぷにぷに電機",
      "album": "SPD GAR 003",
      "duration": "5:39",
      "cover": "https://p3.music.126.net/8f0iukAkuE3Cxua3dcgO-A==/109951165777471927.jpg?param=240y240",
      "glow": "rgba(168, 85, 247, 0.34)",
      "url": "https://music.163.com/#/song?id=1446577055",
      "playCount": 41,
      "score": 1
    },
    {
      "id": "2011881260",
      "name": "Immutable",
      "artist": "Juggernaut.",
      "album": "AD:PIANO IX -Alt-",
      "duration": "5:25",
      "cover": "https://p3.music.126.net/KnNNRtl2BOcf5DJlDDhUzw==/109951169525321630.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=2011881260",
      "playCount": 41,
      "score": 1
    },
    {
      "id": "2698726673",
      "name": "wiz Satellite (feat. 紫崎 雪)",
      "artist": "muyu / 紫崎 雪",
      "album": "SPD GAR 004",
      "duration": "3:43",
      "cover": "https://p3.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(249, 115, 22, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726673",
      "playCount": 40,
      "score": 0.98
    },
    {
      "id": "450222978",
      "name": "Monochrome Re.Surgence (feat. F9)",
      "artist": "Feryquitous / F9",
      "album": "AD:PIANO Ⅳ -Monochrome-",
      "duration": "4:50",
      "cover": "https://p3.music.126.net/OdFJT64HU44zgnHS58sXBg==/109951172375063506.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=450222978",
      "playCount": 35,
      "score": 0.85
    },
    {
      "id": "2698726669",
      "name": "My life is mine alone! (feat. ねんね)",
      "artist": "Mylta / ねんね",
      "album": "SPD GAR 004",
      "duration": "3:38",
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726669",
      "playCount": 32,
      "score": 0.78
    },
    {
      "id": "2698726671",
      "name": "Lov3 Me! (feat. mami)",
      "artist": "TSK / KARUT / mami",
      "album": "SPD GAR 004",
      "duration": "2:48",
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726671",
      "playCount": 26,
      "score": 0.63
    }
  ],
  "daily": [
    {
      "id": "3451998047",
      "name": "LOSTSCAPES",
      "artist": "Empty old City",
      "album": "LOSTSCAPES",
      "duration": "3:50",
      "cover": "https://p4.music.126.net/ZjpiROenaMXhZ98oNamn4w==/109951174145120539.jpg?param=240y240",
      "glow": "rgba(168, 85, 247, 0.34)",
      "url": "https://music.163.com/#/song?id=3451998047",
      "reason": "超70%人播放"
    },
    {
      "id": "1809413278",
      "name": "Mazy Metroplex (Extended Mix)",
      "artist": "aran",
      "album": "ARTFCT",
      "duration": "4:48",
      "cover": "https://p4.music.126.net/gdJrwEWzLIKXufW7lehQmQ==/109951165832626727.jpg?param=240y240",
      "glow": "rgba(59, 130, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=1809413278",
      "reason": "超49%人收藏"
    },
    {
      "id": "2618509934",
      "name": "Overdrive Jitterbugs",
      "artist": "SeyriN / Tribbec / Amo Nova / emmo",
      "album": "Overdrive Jitterbugs",
      "duration": "3:06",
      "cover": "https://p4.music.126.net/LTNM5CUdcEJ20vX6A8B9jg==/109951169881872329.jpg?param=240y240",
      "glow": "rgba(244, 63, 94, 0.34)",
      "url": "https://music.163.com/#/song?id=2618509934",
      "reason": "每日个性推荐"
    },
    {
      "id": "3466364384",
      "name": "▓ (tokonagi)",
      "artist": "∞",
      "album": "▓ (tokonagi)",
      "duration": "2:35",
      "cover": "https://p3.music.126.net/ZAOsOjMOdvSKLO-Bkylzug==/109951174357017313.jpg?param=240y240",
      "glow": "rgba(6, 182, 212, 0.34)",
      "url": "https://music.163.com/#/song?id=3466364384",
      "reason": "每日个性推荐"
    },
    {
      "id": "3677447419",
      "name": "Iron Arteries",
      "artist": "USAO",
      "album": "MEGATON KICK 8",
      "duration": "3:47",
      "cover": "https://p3.music.126.net/X_8VrGuIXuKSrqbTqlxoFA==/109951174518475656.jpg?param=240y240",
      "glow": "rgba(245, 158, 11, 0.34)",
      "url": "https://music.163.com/#/song?id=3677447419",
      "reason": "关注的人新歌"
    },
    {
      "id": "2623431063",
      "name": "Glide High",
      "artist": "大久保博",
      "album": "AD:HOUSE 12",
      "duration": "5:19",
      "cover": "https://p4.music.126.net/DFW8GkcfQDaa89cPs_d10w==/109951170035268673.jpg?param=240y240",
      "glow": "rgba(14, 165, 233, 0.34)",
      "url": "https://music.163.com/#/song?id=2623431063",
      "reason": "常听的电子曲风"
    }
  ],
  "wall": [
    {
      "id": "2027310408",
      "name": "宙でおやすみ",
      "artist": "Aiobahn / 長瀬有花",
      "cover": "https://p4.music.126.net/_D61wTBjB2MOC8AK7pWigg==/109951170245088673.jpg?param=240y240",
      "glow": "rgba(244, 63, 94, 0.34)",
      "url": "https://music.163.com/#/song?id=2027310408"
    },
    {
      "id": "3336080601",
      "name": "SAIKAI",
      "artist": "Mili",
      "cover": "https://p4.music.126.net/nk2d3FDYnMdv2eTn8EJeVQ==/109951172544841159.jpg?param=240y240",
      "glow": "rgba(168, 85, 247, 0.34)",
      "url": "https://music.163.com/#/song?id=3336080601"
    },
    {
      "id": "2698726673",
      "name": "wiz Satellite (feat. 紫崎 雪)",
      "artist": "muyu / 紫崎 雪",
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(249, 115, 22, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726673"
    },
    {
      "id": "2698726671",
      "name": "Lov3 Me! (feat. mami)",
      "artist": "TSK / KARUT / mami",
      "cover": "https://p3.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726671"
    },
    {
      "id": "2698726669",
      "name": "My life is mine alone! (feat. ねんね)",
      "artist": "Mylta / ねんね",
      "cover": "https://p3.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726669"
    },
    {
      "id": "1490109035",
      "name": "DROPS (feat. Such)",
      "artist": "Zekk / poplavor / Such",
      "cover": "https://p3.music.126.net/oxi93yAF87vDTRbbcEYo6Q==/109951174159991557.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=1490109035"
    },
    {
      "id": "561307122",
      "name": "ヒステリックナイトガール",
      "artist": "Such / PSYQUI",
      "cover": "https://p3.music.126.net/JeIQ_aaJ9QILCbSVP-KfcQ==/109951164388336842.jpg?param=240y240",
      "glow": "rgba(59, 130, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=561307122"
    },
    {
      "id": "446512251",
      "name": "永久の宴",
      "artist": "Aiobahn / YUC’e",
      "cover": "https://p4.music.126.net/QwsKre6YnhQPbLRoc2lBiw==/109951170976320415.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=446512251"
    },
    {
      "id": "407862631",
      "name": "Connected (Camellia Remix)",
      "artist": "Akira Complex / Hommarju / Yukacco / かめりあ",
      "cover": "https://p3.music.126.net/0pt6TzZfFv3LzPuaxM4JPQ==/109951167679003167.jpg?param=240y240",
      "glow": "rgba(139, 92, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=407862631"
    },
    {
      "id": "3454630176",
      "name": "Darkstar",
      "artist": "Taishi",
      "cover": "https://p4.music.126.net/Ljjddymrgi5aFILliELvLQ==/109951174184191202.jpg?param=240y240",
      "glow": "rgba(236, 72, 153, 0.34)",
      "url": "https://music.163.com/#/song?id=3454630176"
    },
    {
      "id": "3451970037",
      "name": "Melodiniq (long)",
      "artist": "onoken / owl＊tree",
      "cover": "https://p4.music.126.net/kBtxLyGenmG6AtUvBL5SLQ==/109951174144852063.jpg?param=240y240",
      "glow": "rgba(6, 182, 212, 0.34)",
      "url": "https://music.163.com/#/song?id=3451970037"
    },
    {
      "id": "3451970034",
      "name": "絵空の月 (feat. Sennzai) [vocal ver.]",
      "artist": "onoken / Sennzai",
      "cover": "https://p4.music.126.net/kBtxLyGenmG6AtUvBL5SLQ==/109951174144852063.jpg?param=240y240",
      "glow": "rgba(245, 158, 11, 0.34)",
      "url": "https://music.163.com/#/song?id=3451970034"
    },
    {
      "id": "3451517456",
      "name": "別解",
      "artist": "藍月なくる",
      "cover": "https://p3.music.126.net/NRn0HCjU6KydFKjU4f18dA==/109951174139832453.jpg?param=240y240",
      "glow": "rgba(236, 72, 153, 0.34)",
      "url": "https://music.163.com/#/song?id=3451517456"
    },
    {
      "id": "3389115245",
      "name": "letter (feat. 9Lana)",
      "artist": "Aiobahn / 9Lana",
      "cover": "https://p3.music.126.net/QwIMubrKcB82jEsQhkPzAQ==/109951173318684994.jpg?param=240y240",
      "glow": "rgba(236, 72, 153, 0.34)",
      "url": "https://music.163.com/#/song?id=3389115245"
    },
    {
      "id": "3381920762",
      "name": "Lingering Souls",
      "artist": "void (Mournfinale) / AKA",
      "cover": "https://p4.music.126.net/B-fHwF1m_HHhLSIfSLd-hw==/109951173218919142.jpg?param=240y240",
      "glow": "rgba(6, 182, 212, 0.34)",
      "url": "https://music.163.com/#/song?id=3381920762"
    }
  ],
  "topArtists": [
    {
      "id": "1137416",
      "name": "Aiobahn",
      "count": 4,
      "avatar": "https://p4.music.126.net/UjQgPo8cDGwK50mjqhNQng==/109951166155688996.jpg?param=120y120",
      "url": "https://music.163.com/#/artist?id=1137416"
    },
    {
      "id": "0",
      "name": "TSK",
      "count": 4,
      "avatar": "",
      "url": "https://music.163.com/#/artist?id=0"
    },
    {
      "id": "339594",
      "name": "Mili",
      "count": 2,
      "avatar": "https://p4.music.126.net/K22XYqdOrOEw4l9v2864wQ==/109951163171192039.jpg?param=120y120",
      "url": "https://music.163.com/#/artist?id=339594"
    },
    {
      "id": "34554049",
      "name": "Such",
      "count": 2,
      "avatar": "https://p3.music.126.net/TtPhO-lCLuD8lXDBQgWxLw==/109951166298848062.jpg?param=120y120",
      "url": "https://music.163.com/#/artist?id=34554049"
    }
  ],
  "styles": [
    {
      "label": "常听音乐人",
      "pct": 26
    },
    {
      "label": "多人合作曲",
      "pct": 40
    },
    {
      "label": "高热流行曲",
      "pct": 14
    },
    {
      "label": "小众与探索",
      "pct": 20
    }
  ]
};
