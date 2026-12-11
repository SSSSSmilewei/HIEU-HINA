test = {
  'name': 'movies-5',
  'points': 1,
  'suites': [
    {
      'cases': [
        {
          'code': r"""
sqlite> .read movies.sql
sqlite> .read movies/5.sql
663762ca57f8fbb25c84a604972da1c0
2bf18c6e1c35309cd7dd69f4d1ab56cf
229f3a25f897656446571c4bfac2f1ed
224659b040bd3cc4d5dcf214d2722f97
83acd73cd102781841188de74980a6bd
00d5646e07faea84183527ca0c826a70
12de528f0899afd27fc6bd8c3870622e
dec388d7d302efff385eef63f0f84d37
1dcce8050aa06531bd4874c6cd0f501b
19a2282fd81ada14246f0ec312aad628
03850c012e0b1618602a7fe3990ffd5f
38d944d05e6114ad0fdede131c113a63
ad9f6ec18796fd0bee001f9864f94c59
8578470d78b860d108a5033be5d967e2
373e717a24352feec5fc17861ba4fe3b
d555a9923e523159d0092c4aba24c97f
a701a00e50d865c9bbb64b857916bfaa
46bc4e871becd4a377ef989bd39db628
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
