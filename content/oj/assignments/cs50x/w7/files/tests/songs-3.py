test = {
  'name': 'songs-3',
  'points': 1,
  'suites': [
    {
      'cases': [
        {
          'code': r"""
sqlite> .read songs.sql
sqlite> .read songs/3.sql
3b33169829d65ecccca877de1878df41
7893b73190b7d0e760dea7906e87c47c
2086b66ac2b94179f92492836802682e
91f3b62ce8e38fcc2269748e69d35a10
877168b8c004d855c521c3e01466b987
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
