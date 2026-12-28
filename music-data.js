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
  "updatedAt": "2026-12-28 17:38",
  "profile": {
    "uid": "1957735033",
    "nickname": "233wr"
  },
  "recent": [
    {
      "id": "1325711115",
      "name": "伤害",
      "artist": "陈绮贞",
      "album": "沙发海",
      "duration": "4:16",
      "cover": "https://p4.music.126.net/kCi0Cy3rR-OpRtc7ISkZ-A==/109951163725046743.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=1325711115"
    },
    {
      "id": "1446577055",
      "name": "On The West Coastline",
      "artist": "Dirty Androids / ぷにぷに電機",
      "album": "SPD GAR 003",
      "duration": "5:39",
      "cover": "https://p4.music.126.net/8f0iukAkuE3Cxua3dcgO-A==/109951165777471927.jpg?param=240y240",
      "glow": "rgba(168, 85, 247, 0.34)",
      "url": "https://music.163.com/#/song?id=1446577055"
    },
    {
      "id": "3381920762",
      "name": "Lingering Souls",
      "artist": "void (Mournfinale) / AKA",
      "album": "AD:PIANO X",
      "duration": "5:05",
      "cover": "https://p4.music.126.net/B-fHwF1m_HHhLSIfSLd-hw==/109951173218919142.jpg?param=240y240",
      "glow": "rgba(6, 182, 212, 0.34)",
      "url": "https://music.163.com/#/song?id=3381920762"
    },
    {
      "id": "3336080601",
      "name": "SAIKAI",
      "artist": "Mili",
      "album": "SAIKAI",
      "duration": "5:23",
      "cover": "https://p4.music.126.net/nk2d3FDYnMdv2eTn8EJeVQ==/109951172544841159.jpg?param=240y240",
      "glow": "rgba(168, 85, 247, 0.34)",
      "url": "https://music.163.com/#/song?id=3336080601"
    },
    {
      "id": "2695673729",
      "name": "Hope feat. Denise Sherwood",
      "artist": "Silent Poets / Denise Sherwood",
      "album": "Hope",
      "duration": "4:29",
      "cover": "https://p4.music.126.net/WLK_8_SEBN-RhNBnvag0MA==/109951170948176294.jpg?param=240y240",
      "glow": "rgba(168, 85, 247, 0.34)",
      "url": "https://music.163.com/#/song?id=2695673729"
    },
    {
      "id": "2150762034",
      "name": "Hitech Intuition",
      "artist": "tn-shi",
      "album": "HiTECH ALLiON",
      "duration": "5:11",
      "cover": "https://p3.music.126.net/N9GcyeTUYbQC-Zk2wwqT8g==/109951170952768187.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=2150762034"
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
      "cover": "https://p4.music.126.net/KnNNRtl2BOcf5DJlDDhUzw==/109951169525321630.jpg?param=240y240",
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
      "playCount": 39,
      "score": 0.95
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
      "playCount": 31,
      "score": 0.76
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
      "playCount": 25,
      "score": 0.61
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
      "id": "2698278489",
      "name": "⊇繧�レよ☆ス〒≠ナょ魔シ去!！⋆。:゜・*☽ (feat. 名前シレズ)",
      "artist": "佐藤乃子 / 名前シレズ",
      "album": "WELCOME TO THE INTERNET",
      "duration": "2:46",
      "cover": "https://p4.music.126.net/0mj0kbC4MKaWJyt1SQvo1A==/109951170849060958.jpg?param=240y240",
      "glow": "rgba(244, 63, 94, 0.34)",
      "url": "https://music.163.com/#/song?id=2698278489",
      "reason": "超76%人播放"
    },
    {
      "id": "2137516044",
      "name": "Evocation",
      "artist": "KOAN Sound",
      "album": "Evocation",
      "duration": "2:54",
      "cover": "https://p4.music.126.net/JG21Iw0euRV81mF7Biu1_w==/109951171443281257.jpg?param=240y240",
      "glow": "rgba(236, 72, 153, 0.34)",
      "url": "https://music.163.com/#/song?id=2137516044",
      "reason": "每日个性推荐"
    },
    {
      "id": "3342759058",
      "name": "Anaesthesia vol.4",
      "artist": "Iridiumol",
      "album": "Anaesthesia 麻醉 vol.4",
      "duration": "8:24",
      "cover": "https://p3.music.126.net/nii32_TFv9SGjRrykMvdFg==/109951172639213972.jpg?param=240y240",
      "glow": "rgba(99, 102, 241, 0.34)",
      "url": "https://music.163.com/#/song?id=3342759058",
      "reason": "超51%人收藏"
    },
    {
      "id": "28912015",
      "name": "Goodbye To A World",
      "artist": "Porter Robinson",
      "album": "Worlds",
      "duration": "5:28",
      "cover": "https://p3.music.126.net/Miib1BWFNDW3rzF-iBvxtw==/109951166678922477.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=28912015",
      "reason": "十万红心"
    },
    {
      "id": "3677628356",
      "name": "η",
      "artist": "seatrus",
      "album": "η",
      "duration": "6:24",
      "cover": "https://p4.music.126.net/KrgQuE1ApQ71pZ4Ejr9YOA==/109951174520361202.jpg?param=240y240",
      "glow": "rgba(244, 63, 94, 0.34)",
      "url": "https://music.163.com/#/song?id=3677628356",
      "reason": "关注的人新歌"
    }
  ],
  "wall": [
    {
      "id": "3336080601",
      "name": "SAIKAI",
      "artist": "Mili",
      "cover": "https://p3.music.126.net/nk2d3FDYnMdv2eTn8EJeVQ==/109951172544841159.jpg?param=240y240",
      "glow": "rgba(168, 85, 247, 0.34)",
      "url": "https://music.163.com/#/song?id=3336080601"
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
      "cover": "https://p3.music.126.net/B-fHwF1m_HHhLSIfSLd-hw==/109951173218919142.jpg?param=240y240",
      "glow": "rgba(6, 182, 212, 0.34)",
      "url": "https://music.163.com/#/song?id=3381920762"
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
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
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
      "id": "2695673729",
      "name": "Hope feat. Denise Sherwood",
      "artist": "Silent Poets / Denise Sherwood",
      "cover": "https://p3.music.126.net/WLK_8_SEBN-RhNBnvag0MA==/109951170948176294.jpg?param=240y240",
      "glow": "rgba(168, 85, 247, 0.34)",
      "url": "https://music.163.com/#/song?id=2695673729"
    },
    {
      "id": "2150762034",
      "name": "Hitech Intuition",
      "artist": "tn-shi",
      "cover": "https://p3.music.126.net/N9GcyeTUYbQC-Zk2wwqT8g==/109951170952768187.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=2150762034"
    },
    {
      "id": "2046777507",
      "name": "良いお菓子と悪いお菓子 (ft. L4hee)",
      "artist": "Asatsumei / L4hee",
      "cover": "https://p3.music.126.net/dXoZUh5zEUYJo7LcBH--UQ==/109951168606904331.jpg?param=240y240",
      "glow": "rgba(236, 72, 153, 0.34)",
      "url": "https://music.163.com/#/song?id=2046777507"
    },
    {
      "id": "2027310408",
      "name": "宙でおやすみ",
      "artist": "Aiobahn / 長瀬有花",
      "cover": "https://p4.music.126.net/_D61wTBjB2MOC8AK7pWigg==/109951170245088673.jpg?param=240y240",
      "glow": "rgba(244, 63, 94, 0.34)",
      "url": "https://music.163.com/#/song?id=2027310408"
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
      "id": "1452385369",
      "name": "Fragments",
      "artist": "Aiobahn / KOCHO",
      "cover": "https://p4.music.126.net/fD2eNnnI6sKJGPDou5KqZg==/109951172448349660.jpg?param=240y240",
      "glow": "rgba(99, 102, 241, 0.34)",
      "url": "https://music.163.com/#/song?id=1452385369"
    },
    {
      "id": "1446577055",
      "name": "On The West Coastline",
      "artist": "Dirty Androids / ぷにぷに電機",
      "cover": "https://p3.music.126.net/8f0iukAkuE3Cxua3dcgO-A==/109951165777471927.jpg?param=240y240",
      "glow": "rgba(168, 85, 247, 0.34)",
      "url": "https://music.163.com/#/song?id=1446577055"
    },
    {
      "id": "1325711115",
      "name": "伤害",
      "artist": "陈绮贞",
      "cover": "https://p3.music.126.net/kCi0Cy3rR-OpRtc7ISkZ-A==/109951163725046743.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=1325711115"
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
      "count": 3,
      "avatar": "",
      "url": "https://music.163.com/#/artist?id=0"
    },
    {
      "id": "339594",
      "name": "Mili",
      "count": 1,
      "avatar": "https://p4.music.126.net/K22XYqdOrOEw4l9v2864wQ==/109951163171192039.jpg?param=120y120",
      "url": "https://music.163.com/#/artist?id=339594"
    },
    {
      "id": "12054347",
      "name": "YUC’e",
      "count": 1,
      "avatar": "https://p3.music.126.net/-0-0z3C75LqmJ4luIkGszg==/109951166292115407.jpg?param=120y120",
      "url": "https://music.163.com/#/artist?id=12054347"
    }
  ],
  "styles": [
    {
      "label": "常听音乐人",
      "pct": 26
    },
    {
      "label": "多人合作曲",
      "pct": 39
    },
    {
      "label": "高热流行曲",
      "pct": 22
    },
    {
      "label": "小众与探索",
      "pct": 13
    }
  ]
};
