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
  "updatedAt": "2027-01-01 10:22",
  "profile": {
    "uid": "1957735033",
    "nickname": "233wr"
  },
  "recent": [
    {
      "id": "2698726669",
      "name": "My life is mine alone! (feat. ねんね)",
      "artist": "Mylta / ねんね",
      "album": "SPD GAR 004",
      "duration": "3:38",
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726669"
    },
    {
      "id": "2698728522",
      "name": "Fly Away (feat. Gurni.)",
      "artist": "Inverted Silence / Gurni.",
      "album": "SPD GAR 004",
      "duration": "2:56",
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(59, 130, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=2698728522"
    },
    {
      "id": "2698726673",
      "name": "wiz Satellite (feat. 紫崎 雪)",
      "artist": "muyu / 紫崎 雪",
      "album": "SPD GAR 004",
      "duration": "3:43",
      "cover": "https://p3.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(249, 115, 22, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726673"
    },
    {
      "id": "2698726672",
      "name": "DON'T (feat. RANASOL)",
      "artist": "asuzora / RANASOL",
      "album": "SPD GAR 004",
      "duration": "3:04",
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726672"
    },
    {
      "id": "32303030",
      "name": "WHITE ALBUM",
      "artist": "平野綾",
      "album": "WHITE ALBUM ～綴られる冬の想い出～ ORIGINAL SOUNDTRACK",
      "duration": "4:41",
      "cover": "https://p3.music.126.net/NN-AEi5dGnBb9YQwd0_sdQ==/7824124744135817.jpg?param=240y240",
      "glow": "rgba(245, 158, 11, 0.34)",
      "url": "https://music.163.com/#/song?id=32303030"
    },
    {
      "id": "2698726671",
      "name": "Lov3 Me! (feat. mami)",
      "artist": "TSK / KARUT / mami",
      "album": "SPD GAR 004",
      "duration": "2:48",
      "cover": "https://p3.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726671"
    }
  ],
  "topSongs": [
    {
      "id": "2698726673",
      "name": "wiz Satellite (feat. 紫崎 雪)",
      "artist": "muyu / 紫崎 雪",
      "album": "SPD GAR 004",
      "duration": "3:43",
      "cover": "https://p3.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(249, 115, 22, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726673",
      "playCount": 42,
      "score": 1
    },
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
      "score": 0.98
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
      "score": 0.98
    },
    {
      "id": "450222978",
      "name": "Monochrome Re.Surgence (feat. F9)",
      "artist": "Feryquitous / F9",
      "album": "AD:PIANO Ⅳ -Monochrome-",
      "duration": "4:50",
      "cover": "https://p4.music.126.net/OdFJT64HU44zgnHS58sXBg==/109951172375063506.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=450222978",
      "playCount": 35,
      "score": 0.83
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
      "playCount": 34,
      "score": 0.81
    },
    {
      "id": "2698726671",
      "name": "Lov3 Me! (feat. mami)",
      "artist": "TSK / KARUT / mami",
      "album": "SPD GAR 004",
      "duration": "2:48",
      "cover": "https://p3.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726671",
      "playCount": 28,
      "score": 0.67
    }
  ],
  "daily": [
    {
      "id": "3427070895",
      "name": "ミッドナイト・ソーダ",
      "artist": "Kenichi Chiba / yosumi",
      "album": "AD:HOUSE 14",
      "duration": "3:29",
      "cover": "https://p3.music.126.net/kFghmEbV40W5EXUrKx6Jxw==/109951173839744365.jpg?param=240y240",
      "glow": "rgba(236, 72, 153, 0.34)",
      "url": "https://music.163.com/#/song?id=3427070895",
      "reason": "超70%人播放"
    },
    {
      "id": "3386863181",
      "name": "瑠瑠璃唖",
      "artist": "劇団庭師",
      "album": "Stellaris",
      "duration": "4:13",
      "cover": "https://p4.music.126.net/fEsiZlCD0jxGLu5gOMWMEQ==/109951173288548732.jpg?param=240y240",
      "glow": "rgba(139, 92, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=3386863181",
      "reason": "超50%人收藏"
    },
    {
      "id": "2012460401",
      "name": "Dream Drive",
      "artist": "Go^Ma",
      "album": "AD:HOUSE Winter 3",
      "duration": "4:12",
      "cover": "https://p4.music.126.net/F4QDP2p1d8BRp1UZXn6Qrg==/109951168468281736.jpg?param=240y240",
      "glow": "rgba(20, 184, 166, 0.34)",
      "url": "https://music.163.com/#/song?id=2012460401",
      "reason": "每日个性推荐"
    },
    {
      "id": "3458756693",
      "name": "Château de cartes",
      "artist": "Inverted Silence / Pernelle",
      "album": "Château de cartes",
      "duration": "2:43",
      "cover": "https://p4.music.126.net/Ly4-xoAOH1BWEUe_F0i5UA==/109951174245248291.jpg?param=240y240",
      "glow": "rgba(249, 115, 22, 0.34)",
      "url": "https://music.163.com/#/song?id=3458756693",
      "reason": "常听的电子曲风"
    },
    {
      "id": "3680208019",
      "name": "Silver Hush",
      "artist": "Taishi",
      "album": "AD:Progressive House 5",
      "duration": "6:52",
      "cover": "https://p4.music.126.net/W4TRDxsL4k2uskgLFS7Jkw==/109951174566160555.jpg?param=240y240",
      "glow": "rgba(139, 92, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=3680208019",
      "reason": "关注的人新歌"
    },
    {
      "id": "558560632",
      "name": "Crystal Clear and Nothing (feat. Kanata.N)",
      "artist": "sky_delta / Kanata.N",
      "album": "FÜGENE 02",
      "duration": "3:32",
      "cover": "https://p4.music.126.net/LQv7Inxkhf4GXLh2w6l3XA==/109951165778560012.jpg?param=240y240",
      "glow": "rgba(99, 102, 241, 0.34)",
      "url": "https://music.163.com/#/song?id=558560632",
      "reason": "你关注的艺人"
    }
  ],
  "wall": [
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
      "id": "2027310408",
      "name": "宙でおやすみ",
      "artist": "Aiobahn / 長瀬有花",
      "cover": "https://p3.music.126.net/_D61wTBjB2MOC8AK7pWigg==/109951170245088673.jpg?param=240y240",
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
      "id": "32303030",
      "name": "WHITE ALBUM",
      "artist": "平野綾",
      "cover": "https://p4.music.126.net/NN-AEi5dGnBb9YQwd0_sdQ==/7824124744135817.jpg?param=240y240",
      "glow": "rgba(245, 158, 11, 0.34)",
      "url": "https://music.163.com/#/song?id=32303030"
    },
    {
      "id": "2698728525",
      "name": "NoEscape (feat. ユキムラチャン！)",
      "artist": "Mysteka / ユキムラチャン！",
      "cover": "https://p3.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(245, 158, 11, 0.34)",
      "url": "https://music.163.com/#/song?id=2698728525"
    },
    {
      "id": "2698728524",
      "name": "hollow note (feat. Kanata.N)",
      "artist": "zeroth / Kanata.N",
      "cover": "https://p3.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(139, 92, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=2698728524"
    },
    {
      "id": "2698728523",
      "name": "ハロー・アンド・グッバイ (feat. yoei.)",
      "artist": "Mameyudoufu / yoei.",
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(14, 165, 233, 0.34)",
      "url": "https://music.163.com/#/song?id=2698728523"
    },
    {
      "id": "2698728522",
      "name": "Fly Away (feat. Gurni.)",
      "artist": "Inverted Silence / Gurni.",
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(59, 130, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=2698728522"
    },
    {
      "id": "2698726672",
      "name": "DON'T (feat. RANASOL)",
      "artist": "asuzora / RANASOL",
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(16, 185, 129, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726672"
    },
    {
      "id": "2698726670",
      "name": "ボーイ・ミート・ミー！ (feat. Eye)",
      "artist": "lapix / Avans / Eye",
      "cover": "https://p4.music.126.net/U7yzvZvwHQBj7OIQXpF1Pg==/109951170881571353.jpg?param=240y240",
      "glow": "rgba(236, 72, 153, 0.34)",
      "url": "https://music.163.com/#/song?id=2698726670"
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
      "id": "561307122",
      "name": "ヒステリックナイトガール",
      "artist": "Such / PSYQUI",
      "cover": "https://p4.music.126.net/JeIQ_aaJ9QILCbSVP-KfcQ==/109951164388336842.jpg?param=240y240",
      "glow": "rgba(59, 130, 246, 0.34)",
      "url": "https://music.163.com/#/song?id=561307122"
    }
  ],
  "topArtists": [
    {
      "id": "0",
      "name": "TSK",
      "count": 6,
      "avatar": "",
      "url": "https://music.163.com/#/artist?id=0"
    },
    {
      "id": "1137416",
      "name": "Aiobahn",
      "count": 4,
      "avatar": "https://p4.music.126.net/UjQgPo8cDGwK50mjqhNQng==/109951166155688996.jpg?param=120y120",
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
      "id": "57847852",
      "name": "yoei.",
      "count": 2,
      "avatar": "https://p3.music.126.net/VnZiScyynLG7atLIZ2YPkw==/18686200114669622.jpg?param=120y120",
      "url": "https://music.163.com/#/artist?id=57847852"
    }
  ],
  "styles": [
    {
      "label": "常听音乐人",
      "pct": 16
    },
    {
      "label": "多人合作曲",
      "pct": 50
    },
    {
      "label": "高热流行曲",
      "pct": 12
    },
    {
      "label": "小众与探索",
      "pct": 22
    }
  ]
};
