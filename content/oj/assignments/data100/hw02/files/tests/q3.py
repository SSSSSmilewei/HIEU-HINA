test = {
  'name': 'q3',
  'points': 1,
  'suites': [
    {
      'cases': [
        {
          'code': r"""
sqlite> .read imdbmini.sql
sqlite> .read q3.sql
46b019c332035113c93215d68fe41122
470af451a0248b1f0c6390892689945c
1066f1e0a31d2e5b4be47df6f1c95539
9f05163aac97f949185cf97d0ca7b233
454a1ef18dee306b30b28917eb80c515
# locked
          """,
          'hidden': False,
          'locked': True,
          'multiline': False
        }
      ],
      'ordered': True,
      'scored': True,
      'setup': '',
      'teardown': '',
      'type': 'sqlite'
    }
  ]
}
