test = {
  'name': 'songs-4',
  'points': 1,
  'suites': [
    {
      'cases': [
        {
          'code': r"""
sqlite> .read songs.sql
sqlite> .read songs/4.sql
8f58fabc16d3f6bf48a40716c35b4273
f5febf0f504d61c95e55849f56d05b3a
40dcab63234deed6cd632869b882b817
0224a1498699b40174ddd36471f6692f
51a2243c8c1f5ddc5da3ddb795612beb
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
