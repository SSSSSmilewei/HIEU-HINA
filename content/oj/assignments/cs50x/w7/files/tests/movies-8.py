test = {
  'name': 'movies-8',
  'points': 1,
  'suites': [
    {
      'cases': [
        {
          'code': r"""
sqlite> .read movies.sql
sqlite> .read movies/8.sql
3f4b869d51049376767e7ba1ad8da13d
7667efd52b46a01d6f489a8f6b8307c5
4c01dfe908a16fe91f40f7f6f56cac14
5d80b64a4a35776468744031472433df
457c76f4d9709d173c4b4bb88491b2c0
8d8866fbe8ea409b0d86f36e8a4ca660
0fdd7580c4d0a927e1f6d53d5951a9f2
60b3c360408b1c1df1f9c82c0821a096
15fd19fcd836d27df216da38c658dc77
f5a77d8813acd42ca2d05220a5b1eec4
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
