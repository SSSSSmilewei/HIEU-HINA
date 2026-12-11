test = {
  'name': 'songs-8',
  'points': 1,
  'suites': [
    {
      'cases': [
        {
          'code': r"""
sqlite> .read songs.sql
sqlite> .read songs/8.sql
c26a4a347bbaf358cd8d4f85c7b27a4b
5865b528d7c5f7e27e0b36b00648ac75
09910a9741324b0f2a32426f946d52c6
072553f13c48a6b93e1dc2a0dd239d74
9addee053f57a51377053647f7be2726
28f2a8e728d702e437beee59de89d996
b82914f93ad20218e632f10d8fe47910
cb86168e1f51470c8d41b564ec3b6f76
3d76ec4b7f336c9c44e57cb9a238a0a4
db34577ff9aabafeb8784b67c7b9f016
784aa5793ae5e3200deda03dd938dcab
867f1bb76a289573b9e69280c39d7a79
c79fa3ab62e6b0d37e276528cbc11225
553e002155564629453a9a2d78da1405
f0ef15fe0cbb2ea66c9a6cf5fd617f35
0224a1498699b40174ddd36471f6692f
aeefc0a88a6260bfcbb473ecfb32cac9
ef3badc741c05eb697f2948291918890
# locked
          """,
          'hidden': False,
          'locked': True,
          'multiline': False
        }
      ],
      'ordered': False,
      'scored': True,
      'setup': '',
      'teardown': '',
      'type': 'sqlite'
    }
  ]
}
