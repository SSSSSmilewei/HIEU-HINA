test = {
  'name': 'songs-6',
  'points': 1,
  'suites': [
    {
      'cases': [
        {
          'code': r"""
sqlite> .read songs.sql
sqlite> .read songs/6.sql
c26a4a347bbaf358cd8d4f85c7b27a4b
5865b528d7c5f7e27e0b36b00648ac75
69b406925a254cc7738dd8b60737460d
178c8c9a61463f845a80588590ca795b
4de7fcd720cdf50936a5186f9a579102
fa732f9daa1968a08daddf515508f9fd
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
