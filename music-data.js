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
  "updatedAt": "2026-12-31 10:07",
  "profile": {
    "uid": "1957735033",
    "nickname": "233wr"
  },
  "recent": [
    {
      "id": "526464676",
      "name": "土曜日の雨は",
      "artist": "b/bqスタヂオ",
      "album": "AD:PIANO V -Noir-",
      "duration": "3:37",
      "cover": "https://p4.music.126.net/qzA3USnYCaFPRdVxuPyLQQ==/109951172354794950.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=526464676"
    },
    {
      "id": "450222986",
      "name": "Illumi",
      "artist": "月代彩",
      "album": "AD:PIANO Ⅳ -Monochrome-",
      "duration": "3:43",
      "cover": "https://p3.music.126.net/OdFJT64HU44zgnHS58sXBg==/109951172375063506.jpg?param=240y240",
      "glow": "rgba(99, 102, 241, 0.34)",
      "url": "https://music.163.com/#/song?id=450222986"
    },
    {
      "id": "3381921961",
      "name": "The Story So Far",
      "artist": "月代彩",
      "album": "AD:PIANO X",
      "duration": "5:15",
      "cover": "https://p3.music.126.net/B-fHwF1m_HHhLSIfSLd-hw==/109951173218919142.jpg?param=240y240",
      "glow": "rgba(139, 92, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=3381921961"
    },
    {
      "id": "3381920778",
      "name": "最後の惑星",
      "artist": "Chroma / 黒魔",
      "album": "AD:PIANO X",
      "duration": "4:02",
      "cover": "https://p3.music.126.net/B-fHwF1m_HHhLSIfSLd-hw==/109951173218919142.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=3381920778"
    },
    {
      "id": "3440479661",
      "name": "Cataclysm Cry",
      "artist": "濵田有共",
      "album": "cataclysm cry",
      "duration": "2:55",
      "cover": "https://p3.music.126.net/-GWwTfOv9taRMk0mKh1cRQ==/109951173997735125.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=3440479661"
    },
    {
      "id": "3426079306",
      "name": "Riven Pilgrimage",
      "artist": "rejection / Supire / Eili",
      "album": "Riven Pilgrimage",
      "duration": "2:41",
      "cover": "https://p3.music.126.net/vbFfrnJHH5WYHLeZ1zL7AQ==/109951173825297498.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=3426079306"
    }
  ],
  "topSongs": [
    {
      "id": "1446577055",
      "name": "On The West Coastline",
      "artist": "Dirty Androids / ぷにぷに電機",
      "album": "SPD GAR 003",
      "duration": "5:39",
      "cover": "https://p4.music.126.net/8f0iukAkuE3Cxua3dcgO-A==/109951165777471927.jpg?param=240y240",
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
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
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
      "cover": "https://p3.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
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
      "id": "2620883295",
      "name": "Caroline",
      "artist": "Iridiumol",
      "album": "Caroline",
      "duration": "4:30",
      "cover": "https://p3.music.126.net/3g38LjT1YZOQvUNAZjSKAw==/109951169901990206.jpg?param=240y240",
      "glow": "rgba(244, 63, 94, 0.34)",
      "url": "https://music.163.com/#/song?id=2620883295",
      "reason": "每日个性推荐"
    },
    {
      "id": "2633220870",
      "name": "HYPER SPEED",
      "artist": "picco / VOLTA / NEXTLIGHT",
      "album": "HYPER SPEED",
      "duration": "3:47",
      "cover": "https://p3.music.126.net/R3vNrNKgMxgZL2gQ_G90ag==/109951170012466917.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=2633220870",
      "reason": "超46%人收藏"
    },
    {
      "id": "3374418911",
      "name": "Conversations",
      "artist": "Wooden",
      "album": "Conversations",
      "duration": "3:55",
      "cover": "https://p4.music.126.net/akJgb-1QtANS1chRI5fZbQ==/109951173117231104.jpg?param=240y240",
      "glow": "rgba(59, 130, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=3374418911",
      "reason": "小众佳作"
    },
    {
      "id": "3462872935",
      "name": "code:Leviathan",
      "artist": "kanone",
      "album": "code:Leviathan",
      "duration": "2:47",
      "cover": "https://p3.music.126.net/teCrvvo9jXGx02B3Y4ud7Q==/109951174310469859.jpg?param=240y240",
      "glow": "rgba(6, 182, 212, 0.34)",
      "url": "https://music.163.com/#/song?id=3462872935",
      "reason": "你关注的用户也收藏了"
    },
    {
      "id": "34002336",
      "name": "Good Morning",
      "artist": "月代彩",
      "album": "AD:HOUSE 4",
      "duration": "4:37",
      "cover": "https://p3.music.126.net/Ax-N4CorjDr1Tk8jHuv1KQ==/109951166274986808.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=34002336",
      "reason": "每日个性推荐"
    },
    {
      "id": "3394816736",
      "name": "月葬",
      "artist": "黒魔 / Rintaro Soma",
      "album": "月葬",
      "duration": "2:50",
      "cover": "https://p3.music.126.net/pGqxmT4RXKsj0Rea1oIkFw==/109951173407789420.jpg?param=240y240",
      "glow": "rgba(168, 85, 247, 0.34)",
      "url": "https://music.163.com/#/song?id=3394816736",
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
      "cover": "https://p3.music.126.net/nk2d3FDYnMdv2eTn8EJeVQ==/109951172544841159.jpg?param=240y240",
      "glow": "rgba(168, 85, 247, 0.34)",
      "url": "https://music.163.com/#/song?id=3336080601"
    },
    {
      "id": "2698726673",
      "name": "wiz Satellite (feat. 紫崎 雪)",
      "artist": "muyu / 紫崎 雪",
      "cover": "https://p3.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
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
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726669"
    },
    {
      "id": "1490109035",
      "name": "DROPS (feat. Such)",
      "artist": "Zekk / poplavor / Such",
      "cover": "https://p4.music.126.net/oxi93yAF87vDTRbbcEYo6Q==/109951174159991557.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=1490109035"
    },
    {
      "id": "561307122",
      "name": "ヒステリックナイトガール",
      "artist": "Such / PSYQUI",
      "cover": "https://p4.music.126.net/JeIQ_aaJ9QILCbSVP-KfcQ==/109951164388336842.jpg?param=240y240",
      "glow": "rgba(59, 130, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=561307122"
    },
    {
      "id": "450222986",
      "name": "Illumi",
      "artist": "月代彩",
      "cover": "https://p4.music.126.net/OdFJT64HU44zgnHS58sXBg==/109951172375063506.jpg?param=240y240",
      "glow": "rgba(99, 102, 241, 0.34)",
      "url": "https://music.163.com/#/song?id=450222986"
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
      "cover": "https://p4.music.126.net/0pt6TzZfFv3LzPuaxM4JPQ==/109951167679003167.jpg?param=240y240",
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
      "cover": "https://p4.music.126.net/NRn0HCjU6KydFKjU4f18dA==/109951174139832453.jpg?param=240y240",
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
    }
  ],
  "topArtists": [
    {
      "id": "0",
      "name": "TSK",
      "count": 5,
      "avatar": "",
      "url": "https://music.163.com/#/artist?id=0"
    },
    {
      "id": "1137416",
      "name": "Aiobahn",
      "count": 4,
      "avatar": "https://p3.music.126.net/UjQgPo8cDGwK50mjqhNQng==/109951166155688996.jpg?param=120y120",
      "url": "https://music.163.com/#/artist?id=1137416"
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
      "avatar": "https://p4.music.126.net/TtPhO-lCLuD8lXDBQgWxLw==/109951166298848062.jpg?param=120y120",
      "url": "https://music.163.com/#/artist?id=34554049"
    }
  ],
  "styles": [
    {
      "label": "常听音乐人",
      "pct": 22
    },
    {
      "label": "多人合作曲",
      "pct": 39
    },
    {
      "label": "高热流行曲",
      "pct": 20
    },
    {
      "label": "小众与探索",
      "pct": 19
    }
  ]
};
