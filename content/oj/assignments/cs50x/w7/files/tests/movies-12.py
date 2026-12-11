test = {
  'name': 'movies-12',
  'points': 1,
  'suites': [
    {
      'cases': [
        {
          'code': r"""
sqlite> .read movies.sql
sqlite> .read movies/12.sql
c6dc995559c28d98731a832ba61b9ca1
9fdd55d1fb3debefb970ada3cab93e09
2ad30ad8a7eb2f5c4a7dec2eb19c847f
12c46f8174bef80261717050fd1ae93d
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
