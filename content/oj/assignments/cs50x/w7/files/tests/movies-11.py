test = {
  'name': 'movies-11',
  'points': 1,
  'suites': [
    {
      'cases': [
        {
          'code': r"""
sqlite> .read movies.sql
sqlite> .read movies/11.sql
f5bc1b19b36b7d26c5842b9b151601a5
f5bc1b19b36b7d26c5842b9b151601a5
6412c0f367aaf2220cd89dc352aeeb0a
6412c0f367aaf2220cd89dc352aeeb0a
dc7148ddf1dc0976fbfd9e7732d3e025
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
