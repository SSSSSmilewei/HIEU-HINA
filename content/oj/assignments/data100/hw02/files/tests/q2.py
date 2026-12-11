test = {
  'name': 'q2',
  'points': 1,
  'suites': [
    {
      'cases': [
        {
          'code': r"""
sqlite> .read imdbmini.sql
sqlite> .read q2.sql
0b28d229f5eb892c588891d5a837fb22
4f00288ecabe79b12adbddb55ec6c492
0f83041660b15904b0dcb32896b391d8
e64d5e6d5d4b0e0caa0457f89d19388b
75293f539145ff49b7117f7253cf639f
b993b427ee415392f37cd85f81e97d41
1f41846e166b877a51a157e763a69d6f
b38db997637ba8d90322ef2ba4e82ecd
e19d1b1afe6526a2a5b4ec5fd9004f09
ac34fc974773b6811dea6de0ec48f4d8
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
