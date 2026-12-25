/**
 * 数据库结构。Worker 启动后第一次收到请求时自动建表/升级，部署时不需要另外跑迁移命令。
 * 新增结构时只在数组末尾追加一组，已经上线的组不要再改。
 *
 * 日期字段 day 一律是北京时间的 "YYYY-MM-DD"；时间字段是 Unix 毫秒。
 */
export const MIGRATIONS: string[][] = [
  [
    // 成员：学号 + 姓名 + 口令（v2 起改为自己设密码，v5 起改为邀请码注册）
    `CREATE TABLE IF NOT EXISTS users (
      id TEXT PRIMARY KEY,
      student_no TEXT NOT NULL UNIQUE,
      name TEXT NOT NULL,
      class_name TEXT,
      passcode_hash TEXT UNIQUE,
      status TEXT NOT NULL DEFAULT 'active',
      created_at INTEGER NOT NULL,
      updated_at INTEGER NOT NULL
    )`,
    // 晚自习打卡：给学校看，只记每晚一次，不算连续天数
    `CREATE TABLE IF NOT EXISTS checkins (
      user_id TEXT NOT NULL,
      day TEXT NOT NULL,
      session TEXT NOT NULL DEFAULT 'evening',
      at INTEGER NOT NULL,
      ip TEXT,
      PRIMARY KEY (user_id, day, session)
    )`,
    `CREATE INDEX IF NOT EXISTS checkins_by_day ON checkins(day, session)`,
    // 站内学习记录：打卡、完成课时、提问、回答……热力图“协会平台”那一行从这里汇总
    `CREATE TABLE IF NOT EXISTS activity_events (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id TEXT NOT NULL,
      day TEXT NOT NULL,
      kind TEXT NOT NULL,
      ref TEXT,
      at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS activity_by_user_day ON activity_events(user_id, day)`,
    // 外部平台绑定；secret_enc 是加密后的学员令牌（例如墨墨背单词）
    `CREATE TABLE IF NOT EXISTS bindings (
      user_id TEXT NOT NULL,
      source TEXT NOT NULL,
      handle TEXT NOT NULL,
      secret_enc TEXT,
      created_at INTEGER NOT NULL,
      synced_at INTEGER,
      last_error TEXT,
      PRIMARY KEY (user_id, source)
    )`,
    // 外部平台每日数据：同步时只增改不删除，只给最近几天的平台靠它攒历史
    `CREATE TABLE IF NOT EXISTS external_daily (
      user_id TEXT NOT NULL,
      source TEXT NOT NULL,
      day TEXT NOT NULL,
      count INTEGER NOT NULL,
      PRIMARY KEY (user_id, source, day)
    )`,
    // 讨论：页面上的蓝点提问（kind=pin）和置顶内容（kind=post）是同一种东西
    `CREATE TABLE IF NOT EXISTS threads (
      id TEXT PRIMARY KEY,
      kind TEXT NOT NULL,
      author_id TEXT,
      page_key TEXT,
      anchor_key TEXT,
      anchor_label TEXT,
      x_pct REAL,
      y_pct REAL,
      snippet TEXT,
      title TEXT,
      visibility TEXT NOT NULL DEFAULT 'public',
      status TEXT NOT NULL DEFAULT 'open',
      pinned_at INTEGER,
      featured_at INTEGER,
      created_at INTEGER NOT NULL,
      updated_at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS threads_by_page ON threads(page_key, created_at)`,
    `CREATE INDEX IF NOT EXISTS threads_pinned ON threads(pinned_at)`,
    // 讨论里的每条消息；author_kind 区分成员、会长、Agent
    `CREATE TABLE IF NOT EXISTS thread_messages (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      thread_id TEXT NOT NULL,
      author_kind TEXT NOT NULL,
      author_id TEXT,
      body TEXT NOT NULL,
      created_at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS thread_messages_by_thread ON thread_messages(thread_id, created_at)`,
    // Agent 每人每天的使用次数，用来限额
    `CREATE TABLE IF NOT EXISTS agent_usage (
      user_id TEXT NOT NULL,
      day TEXT NOT NULL,
      count INTEGER NOT NULL,
      PRIMARY KEY (user_id, day)
    )`,
    `CREATE TABLE IF NOT EXISTS outbox (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      kind TEXT NOT NULL,
      title TEXT NOT NULL,
      body TEXT NOT NULL,
      link TEXT,
      created_at INTEGER NOT NULL,
      sent_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS login_failures (
      ip TEXT NOT NULL,
      at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS login_failures_by_ip ON login_failures(ip, at)`,
    `CREATE TABLE IF NOT EXISTS settings (
      key TEXT PRIMARY KEY,
      value TEXT NOT NULL
    )`,
  ],
  // v2：成员自己设置密码。口令只用来第一次激活账号；设好密码后口令作废，以后用学号 + 密码登录
  [
    `ALTER TABLE users ADD COLUMN password_hash TEXT`,
    `ALTER TABLE users ADD COLUMN password_set_at INTEGER`,
  ],
  // v3（技术方案阶段 0/1）：只做加法，main 上的旧代码照常能跑
  [
    // 会长和老师都是 users 里 role = 'admin' 的账号
    `ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'member'`,
    // 统一事件表加分类：attendance（签到）/ reflection（晨思夜思）/ study（站内学习）
    `ALTER TABLE activity_events ADD COLUMN category TEXT`,
    `UPDATE activity_events SET category = CASE kind WHEN 'checkin' THEN 'attendance' ELSE 'study' END WHERE category IS NULL`,
    // 签到签退：晚自习（evening）和大创场地（venue），各拍一张照片
    `CREATE TABLE IF NOT EXISTS attendance (
      id TEXT PRIMARY KEY,
      user_id TEXT NOT NULL,
      kind TEXT NOT NULL,
      day TEXT NOT NULL,
      in_at INTEGER NOT NULL,
      out_at INTEGER,
      in_photo TEXT,
      out_photo TEXT,
      status TEXT NOT NULL DEFAULT 'open',
      ip TEXT
    )`,
    `CREATE INDEX IF NOT EXISTS attendance_by_user ON attendance(user_id, day)`,
    `CREATE INDEX IF NOT EXISTS attendance_by_day ON attendance(day, kind)`,
    // 旧的晚自习打卡记录搬进新表（没有照片，状态记为已结束）
    `INSERT OR IGNORE INTO attendance (id, user_id, kind, day, in_at, out_at, status, ip)
       SELECT 'legacy-' || user_id || '-' || day, user_id, 'evening', day, at, NULL, 'closed', ip FROM checkins`,
    // 文件：没开通 R2 时，照片直接存这张表（每张约 100 KB）
    `CREATE TABLE IF NOT EXISTS files (
      key TEXT PRIMARY KEY,
      owner_id TEXT,
      mime TEXT NOT NULL,
      size INTEGER NOT NULL,
      data BLOB,
      in_r2 INTEGER NOT NULL DEFAULT 0,
      created_at INTEGER NOT NULL
    )`,
    // 公告栏与比赛卡
    `CREATE TABLE IF NOT EXISTS notices (
      id TEXT PRIMARY KEY,
      kind TEXT NOT NULL,
      title TEXT NOT NULL,
      body TEXT NOT NULL DEFAULT '',
      doc_url TEXT,
      group_info TEXT,
      deadline TEXT,
      tags TEXT,
      pinned INTEGER NOT NULL DEFAULT 0,
      author_id TEXT,
      created_at INTEGER NOT NULL,
      updated_at INTEGER NOT NULL,
      deleted_at INTEGER
    )`,
    `CREATE INDEX IF NOT EXISTS notices_by_time ON notices(deleted_at, pinned, created_at)`,
    `CREATE TABLE IF NOT EXISTS competition_entries (
      notice_id TEXT NOT NULL,
      user_id TEXT NOT NULL,
      team TEXT,
      contact TEXT,
      created_at INTEGER NOT NULL,
      PRIMARY KEY (notice_id, user_id)
    )`,
    // 选课 = 学习区块；课程本身放在仓库 content/courses/ 里
    `CREATE TABLE IF NOT EXISTS enrollments (
      user_id TEXT NOT NULL,
      course_slug TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'active',
      started_at INTEGER NOT NULL,
      target_day TEXT,
      updated_at INTEGER NOT NULL,
      PRIMARY KEY (user_id, course_slug)
    )`,
    `CREATE TABLE IF NOT EXISTS unit_progress (
      user_id TEXT NOT NULL,
      course_slug TEXT NOT NULL,
      unit_id TEXT NOT NULL,
      done_at INTEGER NOT NULL,
      PRIMARY KEY (user_id, course_slug, unit_id)
    )`,
  ],
  // v4：晨思夜思（课程表 App 的晨间 / 晚间一分钟会同步过来）。只做加法
  [
    `CREATE TABLE IF NOT EXISTS reflections (
      user_id TEXT NOT NULL,
      day TEXT NOT NULL,
      slot TEXT NOT NULL CHECK (slot IN ('morning', 'evening')),
      text TEXT NOT NULL,
      source TEXT,
      updated_at INTEGER NOT NULL,
      PRIMARY KEY (user_id, day, slot)
    )`,
  ],
  // v5：账号改造 + 首页欢迎语。只做加法
  [
    // 显示名只用于首页欢迎语，为空时显示真名 name（真名成员自己不能改）
    `ALTER TABLE users ADD COLUMN display_name TEXT`,
    // 上次访问时间（毫秒），用来判断欢迎语的“初来”“久别”，最多每小时写一次
    `ALTER TABLE users ADD COLUMN last_seen_at INTEGER`,
    // 登录版本号：令牌里带着签发时的版本，和库里不一致就失效。重置密码、改密码时加 1，所有设备退出登录
    `ALTER TABLE users ADD COLUMN session_version INTEGER NOT NULL DEFAULT 0`,
    // 邀请码：注册必须用一个，一次性。passcode_hash 列从此只用作“重置码”（忘记密码）
    `CREATE TABLE IF NOT EXISTS invite_codes (
      id TEXT PRIMARY KEY,
      code_hash TEXT NOT NULL UNIQUE,
      hint TEXT NOT NULL,
      note TEXT,
      created_by TEXT,
      created_at INTEGER NOT NULL,
      expires_at INTEGER,
      used_by TEXT,
      used_at INTEGER,
      revoked_at INTEGER
    )`,
    `CREATE INDEX IF NOT EXISTS invite_codes_by_time ON invite_codes(created_at)`,
    // 不再有单独的“会长”登录；第一个管理员是这个学号（和 members.ts 里的 FIRST_ADMIN_STUDENT_NO 一致）
    `UPDATE users SET role = 'admin' WHERE student_no = '254030411'`,
    `DELETE FROM settings WHERE key = 'admin_password_sha256'`,
  ],
  // v6：公告阅读确认。只做加法
  [
    `CREATE TABLE IF NOT EXISTS notice_reads (
      notice_id TEXT NOT NULL,
      user_id TEXT NOT NULL,
      confirmed_at INTEGER NOT NULL,
      PRIMARY KEY (notice_id, user_id)
    )`,
  ],
  // v7：课程包（hiana-course@1）。管理员发布的课程存整包 JSON；练手题做对的记录。只做加法
  [
    `CREATE TABLE IF NOT EXISTS course_packages (
      slug TEXT PRIMARY KEY,
      json TEXT NOT NULL,
      meta TEXT NOT NULL,
      published_by TEXT NOT NULL,
      updated_at INTEGER NOT NULL
    )`,
    `CREATE TABLE IF NOT EXISTS practice_solved (
      user_id TEXT NOT NULL,
      course_slug TEXT NOT NULL,
      item_id TEXT NOT NULL,
      question_id TEXT NOT NULL,
      solved_at INTEGER NOT NULL,
      PRIMARY KEY (user_id, course_slug, item_id, question_id)
    )`,
  ],
  // v8：校内 / 校外账号。只做加法
  [
    // campus = 校内（学号登录）；external = 校外（用户名或邮箱登录）。
    // 校外账号没有学号，student_no 里放 "ext:<id>" 占位（这一列 NOT NULL UNIQUE，改不了表结构），界面上不显示
    `ALTER TABLE users ADD COLUMN kind TEXT NOT NULL DEFAULT 'campus'`,
    `ALTER TABLE users ADD COLUMN username TEXT`,
    `ALTER TABLE users ADD COLUMN email TEXT`,
    // 校外账号的学校 / 单位（选填）
    `ALTER TABLE users ADD COLUMN org TEXT`,
    `CREATE UNIQUE INDEX IF NOT EXISTS users_by_username ON users(username) WHERE username IS NOT NULL`,
    `CREATE UNIQUE INDEX IF NOT EXISTS users_by_email ON users(email) WHERE email IS NOT NULL`,
    // 邀请码决定注册出来的是哪种账号
    `ALTER TABLE invite_codes ADD COLUMN kind TEXT NOT NULL DEFAULT 'campus'`,
  ],
  // v9：签到时的手写签名（files 表里的图片 key）。旧记录和旧版 App 签的没有签名
  [`ALTER TABLE attendance ADD COLUMN in_sign TEXT`],
  // v10：蓝色钉子。钉在讲义某一段（anchor_key + 段内百分比坐标）上的问题，大家都能回复，Agent 的回答也留在里面
  [
    `CREATE TABLE IF NOT EXISTS pins (
      id TEXT PRIMARY KEY,
      user_id TEXT NOT NULL,
      course TEXT NOT NULL,
      item TEXT NOT NULL,
      page TEXT NOT NULL,
      anchor_key TEXT NOT NULL,
      anchor_label TEXT,
      x_pct REAL NOT NULL,
      y_pct REAL NOT NULL,
      snippet TEXT,
      status TEXT NOT NULL DEFAULT 'open',
      created_at INTEGER NOT NULL,
      updated_at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS pins_by_page ON pins(course, page)`,
    `CREATE INDEX IF NOT EXISTS pins_by_status ON pins(status, updated_at)`,
    // author_kind：member（成员）、agent（AI 的回答，user_id 记是谁让 AI 回答的）
    `CREATE TABLE IF NOT EXISTS pin_messages (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      pin_id TEXT NOT NULL,
      user_id TEXT,
      author_kind TEXT NOT NULL DEFAULT 'member',
      body TEXT NOT NULL,
      created_at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS pin_messages_by_pin ON pin_messages(pin_id, created_at)`,
    // “我也想问”
    `CREATE TABLE IF NOT EXISTS pin_votes (
      pin_id TEXT NOT NULL,
      user_id TEXT NOT NULL,
      created_at INTEGER NOT NULL,
      PRIMARY KEY (pin_id, user_id)
    )`,
  ],
  // v11：新生报名（开场动画里的报名表）。只有管理员能看；同一学号再交一次覆盖上一次
  [
    `CREATE TABLE IF NOT EXISTS applications (
      id TEXT PRIMARY KEY,
      student_id TEXT NOT NULL,
      name TEXT NOT NULL,
      class_name TEXT NOT NULL,
      phone TEXT NOT NULL,
      qq TEXT NOT NULL,
      q1 TEXT,
      q2 TEXT,
      q3 TEXT,
      q4 TEXT,
      q5 TEXT,
      status TEXT NOT NULL DEFAULT 'new',
      admin_note TEXT,
      submit_count INTEGER NOT NULL DEFAULT 1,
      created_at INTEGER NOT NULL,
      updated_at INTEGER NOT NULL,
      handled_by TEXT,
      handled_at INTEGER
    )`,
    `CREATE UNIQUE INDEX IF NOT EXISTS applications_by_student ON applications(student_id)`,
    `CREATE INDEX IF NOT EXISTS applications_by_time ON applications(created_at)`,
    // 报名防刷：每个 IP 每小时最多交几次（和 login_failures 一样只存 IP 和时间）
    `CREATE TABLE IF NOT EXISTS application_hits (
      ip TEXT NOT NULL,
      at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS application_hits_by_ip ON application_hits(ip, at)`,
  ],
  // 新生任务的课程证书（先是 CS50x）：学员交证书链接，管理员确认。2026-11 起改成本人点「我已完成」，仍记在这张表里（见 api/start.ts）
  [
    `CREATE TABLE IF NOT EXISTS certificates (
      user_id TEXT NOT NULL,
      course_slug TEXT NOT NULL,
      url TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'pending',
      note TEXT,
      submitted_at INTEGER NOT NULL,
      reviewed_by TEXT,
      reviewed_at INTEGER,
      PRIMARY KEY (user_id, course_slug)
    )`,
    `CREATE INDEX IF NOT EXISTS certificates_by_status ON certificates(status, submitted_at)`,
  ],
  // 蓝色钉子分两种（2026-11）：question 提问（大家都能看、能回复），note 标记（只有本人能看，可以不写字）
  [`ALTER TABLE pins ADD COLUMN kind TEXT NOT NULL DEFAULT 'question'`],
  // 标记可以公开（1）或只给自己（0，默认）；提问不看这一列，本来就公开
  [`ALTER TABLE pins ADD COLUMN is_public INTEGER NOT NULL DEFAULT 0`],
  // v15：闯关（2026-11）。每人每门课一个「仓库」，先存在这里（以后同步到 Forgejo）；只存本人写的文件，官方只读文件和测试是静态文件
  [
    `CREATE TABLE IF NOT EXISTS repo_files (
      user_id TEXT NOT NULL,
      course_slug TEXT NOT NULL,
      path TEXT NOT NULL,
      content TEXT NOT NULL,
      updated_at INTEGER NOT NULL,
      PRIMARY KEY (user_id, course_slug, path)
    )`,
    // 过关记录：判题在浏览器里，第一次通过时记一条（level_id 形如 hog/q01）
    `CREATE TABLE IF NOT EXISTS level_passes (
      user_id TEXT NOT NULL,
      course_slug TEXT NOT NULL,
      level_id TEXT NOT NULL,
      passed_at INTEGER NOT NULL,
      PRIMARY KEY (user_id, course_slug, level_id)
    )`,
  ],
  // v16：OJ 判题（2026-11，docs/workspace.md）：每次「提交」一条记录；每人每题第一次通过记一条；「运行」只记次数用来限流
  [
    `CREATE TABLE IF NOT EXISTS oj_submissions (
      id TEXT PRIMARY KEY,
      user_id TEXT NOT NULL,
      problem TEXT NOT NULL,
      language TEXT NOT NULL,
      files TEXT NOT NULL,
      verdict TEXT NOT NULL,
      passed INTEGER NOT NULL,
      total INTEGER NOT NULL,
      time_ms INTEGER NOT NULL,
      memory_kb INTEGER NOT NULL,
      result TEXT NOT NULL,
      created_at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS oj_submissions_by_user ON oj_submissions(user_id, problem, created_at)`,
    `CREATE INDEX IF NOT EXISTS oj_submissions_by_problem ON oj_submissions(problem, created_at)`,
    `CREATE TABLE IF NOT EXISTS oj_solved (
      user_id TEXT NOT NULL,
      problem TEXT NOT NULL,
      solved_at INTEGER NOT NULL,
      PRIMARY KEY (user_id, problem)
    )`,
    `CREATE TABLE IF NOT EXISTS oj_hits (
      who TEXT NOT NULL,
      at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS oj_hits_by_who ON oj_hits(who, at)`,
  ],
  // v17：学员仓库（Forgejo，故事 2.1）。平台账号 ↔ Forgejo 用户名；哪份作业的起始代码已经提交过；写不进去的提交排队重试
  [
    `CREATE TABLE IF NOT EXISTS forgejo_users (
      user_id TEXT PRIMARY KEY,
      username TEXT NOT NULL UNIQUE,
      created_at INTEGER NOT NULL
    )`,
    `CREATE TABLE IF NOT EXISTS forgejo_dirs (
      user_id TEXT NOT NULL,
      dir TEXT NOT NULL,
      created_at INTEGER NOT NULL,
      PRIMARY KEY (user_id, dir)
    )`,
    `CREATE TABLE IF NOT EXISTS forgejo_queue (
      id TEXT PRIMARY KEY,
      user_id TEXT NOT NULL,
      payload TEXT NOT NULL,
      attempts INTEGER NOT NULL,
      next_at INTEGER NOT NULL,
      last_error TEXT,
      created_at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS forgejo_queue_by_next ON forgejo_queue(next_at)`,
  ],
  // v18：OJ 里的 AI（故事 4.1）。每人每天次数；AI 对每次提交的评语和质量分（综合排行用）
  [
    `CREATE TABLE IF NOT EXISTS oj_ai_usage (
      user_id TEXT NOT NULL,
      day TEXT NOT NULL,
      count INTEGER NOT NULL,
      PRIMARY KEY (user_id, day)
    )`,
    `CREATE TABLE IF NOT EXISTS oj_reviews (
      submission_id TEXT PRIMARY KEY,
      user_id TEXT NOT NULL,
      problem TEXT NOT NULL,
      score INTEGER NOT NULL,
      review TEXT NOT NULL,
      created_at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS oj_reviews_by_user ON oj_reviews(user_id, problem)`,
  ],
  // v19：限时测验（故事 3.5）。一次作答一行：开始时记截止时间，作答随时保存，交卷（或过了截止时间）后判分
  [
    `CREATE TABLE IF NOT EXISTS exam_attempts (
      id TEXT PRIMARY KEY,
      user_id TEXT NOT NULL,
      exam TEXT NOT NULL,
      started_at INTEGER NOT NULL,
      deadline INTEGER NOT NULL,
      answers TEXT NOT NULL DEFAULT '{}',
      saved_at INTEGER,
      submitted_at INTEGER,
      score REAL,
      max_score REAL,
      passed INTEGER,
      detail TEXT
    )`,
    `CREATE INDEX IF NOT EXISTS exam_attempts_by_user ON exam_attempts(user_id, exam, started_at)`,
  ],
  // v20：管理员给某一讲添加的视频源（故事 3.6），和课程包里的视频源合在一起显示
  [
    `CREATE TABLE IF NOT EXISTS video_sources (
      id TEXT PRIMARY KEY,
      course TEXT NOT NULL,
      item TEXT NOT NULL,
      label TEXT NOT NULL,
      url TEXT NOT NULL,
      added_by TEXT NOT NULL,
      created_at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS video_sources_by_item ON video_sources(course, item)`,
  ],
  // v21：个人令牌（故事 2.3，VSCode 插件用）。只存令牌的 SHA-256；撤销后保留一行，记撤销时间。
  // sv 是签发时账号的 session_version：改密码、重置密码以后，旧令牌和其他设备的登录一起失效
  [
    `CREATE TABLE IF NOT EXISTS api_tokens (
      id TEXT PRIMARY KEY,
      user_id TEXT NOT NULL,
      name TEXT NOT NULL,
      hash TEXT NOT NULL UNIQUE,
      hint TEXT NOT NULL,
      sv INTEGER NOT NULL DEFAULT 0,
      created_at INTEGER NOT NULL,
      last_used_at INTEGER,
      revoked_at INTEGER
    )`,
    `CREATE INDEX IF NOT EXISTS api_tokens_by_user ON api_tokens(user_id)`,
  ],
  // v22：VSCode 插件第二版（2026-11-28）。
  // device_logins：插件一键登录（插件拿 device_code 轮询，学员在网页上确认 user_code），
  //   只存 device_code 的 SHA-256；令牌在被取走前暂存在 token 列，取走后清空，10 分钟过期。
  // git_credentials：插件用的 Git 密码，AES-GCM 加密存放（密钥由 SESSION_SECRET 派生），换设备登录插件时复用
  [
    `CREATE TABLE IF NOT EXISTS device_logins (
      device_hash TEXT PRIMARY KEY,
      user_code TEXT NOT NULL UNIQUE,
      client TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'pending',
      user_id TEXT,
      token TEXT,
      created_at INTEGER NOT NULL,
      expires_at INTEGER NOT NULL
    )`,
    `CREATE TABLE IF NOT EXISTS git_credentials (
      user_id TEXT PRIMARY KEY,
      iv TEXT NOT NULL,
      enc TEXT NOT NULL,
      updated_at INTEGER NOT NULL
    )`,
  ],
  // v23：综合排行（故事 5.2）的项目分：管理者确认的项目里程碑。kind 是 start / running / showcase / hackathon，
  // points 只有黑客松获奖用（管理者填 5–15），其余按排行配置里的分数
  [
    `CREATE TABLE IF NOT EXISTS project_milestones (
      id TEXT PRIMARY KEY,
      user_id TEXT NOT NULL,
      kind TEXT NOT NULL,
      points REAL,
      note TEXT NOT NULL DEFAULT '',
      created_by TEXT NOT NULL,
      created_at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS project_milestones_by_user ON project_milestones(user_id)`,
  ],
  // v24：晚自习请假（故事 6.1）。一次申请一段日期（from_day 到 to_day，含首尾），可附一张证明图片；
  // status 是 pending / approved / rejected / cancelled，reply 是管理者的说明
  [
    `CREATE TABLE IF NOT EXISTS leaves (
      id TEXT PRIMARY KEY,
      user_id TEXT NOT NULL,
      from_day TEXT NOT NULL,
      to_day TEXT NOT NULL,
      reason TEXT NOT NULL,
      photo TEXT,
      status TEXT NOT NULL DEFAULT 'pending',
      reply TEXT NOT NULL DEFAULT '',
      reviewed_by TEXT,
      reviewed_at INTEGER,
      created_at INTEGER NOT NULL
    )`,
    `CREATE INDEX IF NOT EXISTS leaves_by_user ON leaves(user_id, from_day)`,
    `CREATE INDEX IF NOT EXISTS leaves_by_status ON leaves(status, created_at)`,
  ],
  // v25：GitHub 式个人主页（2026-11-30）。bio 一句话简介，website / github 个人链接，avatar_key 上传的头像（files 表的 key），
  // pinned_repos 置顶仓库（JSON 数组，最多 6 个仓库名）。主页的 README 不在这里，在仓库服务的「用户名/.profile」仓库
  [
    `ALTER TABLE users ADD COLUMN bio TEXT`,
    `ALTER TABLE users ADD COLUMN website TEXT`,
    `ALTER TABLE users ADD COLUMN github TEXT`,
    `ALTER TABLE users ADD COLUMN avatar_key TEXT`,
    `ALTER TABLE users ADD COLUMN pinned_repos TEXT`,
  ],
  // v26：划线 / 想法 / 讨论（2026-12-16）。pins 加区间定位：start_off / end_off 是相对 anchor_key 块文字开头的字符偏移，
  // quote 被划的原文，prefix / suffix 前后文（重新定位用），color 颜色，style 样式（都可空，旧的点状钉子全是空）。
  // 新表 vocab 是每个人的生词本：word 小写英文，status 是 new / learning / known，ease / interval_days / due_at / reps / lapses 是间隔重复（SM-2）的状态
  [
    `ALTER TABLE pins ADD COLUMN start_off INTEGER`,
    `ALTER TABLE pins ADD COLUMN end_off INTEGER`,
    `ALTER TABLE pins ADD COLUMN quote TEXT`,
    `ALTER TABLE pins ADD COLUMN prefix TEXT`,
    `ALTER TABLE pins ADD COLUMN suffix TEXT`,
    `ALTER TABLE pins ADD COLUMN color TEXT`,
    `ALTER TABLE pins ADD COLUMN style TEXT`,
    `CREATE TABLE IF NOT EXISTS vocab (
      user_id TEXT NOT NULL,
      word TEXT NOT NULL,
      note TEXT,
      context TEXT,
      course TEXT,
      page TEXT,
      status TEXT NOT NULL DEFAULT 'new',
      ease REAL NOT NULL DEFAULT 2.5,
      interval_days REAL NOT NULL DEFAULT 0,
      due_at INTEGER NOT NULL,
      reps INTEGER NOT NULL DEFAULT 0,
      lapses INTEGER NOT NULL DEFAULT 0,
      created_at INTEGER NOT NULL,
      updated_at INTEGER NOT NULL,
      PRIMARY KEY (user_id, word)
    )`,
    `CREATE INDEX IF NOT EXISTS vocab_by_due ON vocab(user_id, due_at)`,
  ],
  // v27：每人每天的次数（2026-12-25）。kind：pin_ai 是钉子里请 AI 回答，checkin_code 是现场口令输错
  [
    `CREATE TABLE IF NOT EXISTS daily_counts (
      user_id TEXT NOT NULL,
      kind TEXT NOT NULL,
      day TEXT NOT NULL,
      count INTEGER NOT NULL,
      PRIMARY KEY (user_id, kind, day)
    )`,
  ],
  // v28：公告「需要每个人确认」（2026-12-24）：打开的才在登录后弹窗，以前的公告都不再弹
  [`ALTER TABLE notices ADD COLUMN must_confirm INTEGER NOT NULL DEFAULT 0`],
];

// 每个数据库连接只迁移一次（Worker 里通常只有一个；测试里每个用例一个内存库）
const ready = new WeakMap<D1Database, Promise<void>>();

export function ensureSchema(db: D1Database): Promise<void> {
  let p = ready.get(db);
  if (!p) {
    p = migrate(db).catch((err) => {
      ready.delete(db);
      throw err;
    });
    ready.set(db, p);
  }
  return p;
}

async function migrate(db: D1Database) {
  await db
    .prepare("CREATE TABLE IF NOT EXISTS _migrations (version INTEGER PRIMARY KEY, applied_at INTEGER NOT NULL)")
    .run();
  const row = await db.prepare("SELECT MAX(version) AS v FROM _migrations").first<{ v: number | null }>();
  const current = row?.v ?? 0;
  for (let i = current; i < MIGRATIONS.length; i++) {
    const statements = MIGRATIONS[i].map((sql) => db.prepare(sql));
    statements.push(db.prepare("INSERT INTO _migrations (version, applied_at) VALUES (?, ?)").bind(i + 1, Date.now()));
    await db.batch(statements);
  }
}

/** 每人每天的次数加一；已经到上限就不加，返回 false。一条语句完成，同时来几个请求也不会超 */
export async function takeDaily(db: D1Database, userId: string, kind: string, day: string, max: number): Promise<boolean> {
  const r = await db
    .prepare("INSERT INTO daily_counts (user_id, kind, day, count) VALUES (?, ?, ?, 1) ON CONFLICT(user_id, kind, day) DO UPDATE SET count = count + 1 WHERE count < ?")
    .bind(userId, kind, day, max)
    .run();
  return (r.meta.changes ?? 0) > 0;
}

/** 没用成（比如 AI 没回应）时把次数还回去 */
export async function giveBackDaily(db: D1Database, userId: string, kind: string, day: string) {
  await db.prepare("UPDATE daily_counts SET count = count - 1 WHERE user_id = ? AND kind = ? AND day = ? AND count > 0").bind(userId, kind, day).run();
}

export async function getSetting(db: D1Database, key: string): Promise<string | null> {
  const row = await db.prepare("SELECT value FROM settings WHERE key = ?").bind(key).first<{ value: string }>();
  return row?.value ?? null;
}

export async function setSetting(db: D1Database, key: string, value: string) {
  await db
    .prepare("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value")
    .bind(key, value)
    .run();
}

export function parseJson<T>(text: string | null | undefined, fallback: T): T {
  if (!text) return fallback;
  try {
    return JSON.parse(text) as T;
  } catch {
    return fallback;
  }
}
