test = {
  'name': 'movies-2',
  'points': 1,
  'suites': [
    {
      'cases': [
        {
          'code': r"""
sqlite> .read movies.sql
sqlite> .read movies/2.sql
63f1cc45654ae3a4f75632c025789d12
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
