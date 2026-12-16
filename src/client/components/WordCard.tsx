import { useEffect, useState } from "react";
import { addWord, canSpeak, lookup, speak, useVocabList } from "../dict";
import { Icon } from "../icons";
import { useMe, useRequireLogin } from "../session";
import { lemmaOf, normalizeWord, parseForms, rankLabel, splitTranslation, tagLabels, type Lookup } from "../../shared/dict";
import { Skeleton, useToast } from "../ui";
import "../styles/vocab.css";

/** 查词卡片：不假设自己放在哪里（讲义里的浮层、词库页、对话框都能用） */
export function WordCard(props: { word: string; context?: string | null; course?: string; page?: string; compact?: boolean; onClose?: () => void }) {
  const { compact, onClose } = props;
  const [word, setWord] = useState(props.word);
  const [res, setRes] = useState<Lookup | null | undefined | "error">(undefined);
  const [tries, setTries] = useState(0);
  const [showDef, setShowDef] = useState(false);
  const [busy, setBusy] = useState(false);
  const { me } = useMe();
  const needLogin = useRequireLogin();
  const toast = useToast();
  const { data: mine } = useVocabList(!!me.role);

  useEffect(() => setWord(props.word), [props.word]);
  useEffect(() => {
    let live = true;
    setRes(undefined);
    setShowDef(false);
    lookup(word).then(
      (r) => live && setRes(r),
      () => live && setRes("error"),
    );
    return () => {
      live = false;
    };
  }, [word, tries]);

  const headword = res && res !== "error" ? res.entry.w : normalizeWord(word) || word;
  const key = normalizeWord(headword);
  const saved = !!mine?.some((x) => x.word === key);

  const save = async () => {
    if (needLogin() || busy || saved) return;
    setBusy(true);
    try {
      await addWord({ word: key, context: props.context ?? undefined, course: props.course, page: props.page });
      toast("已加入生词本");
    } catch (e) {
      toast(e instanceof Error ? e.message : "加入失败", "error");
    } finally {
      setBusy(false);
    }
  };

  const cls = `wc${compact ? " wc-compact" : ""}`;
  const q = encodeURIComponent(normalizeWord(word) || word);

  if (res === undefined)
    return (
      <div className={cls} aria-busy="true" aria-label="正在查词">
        <Skeleton h={28} w="45%" />
        <Skeleton h={16} w="30%" />
        <Skeleton h={60} />
      </div>
    );

  if (res === "error")
    return (
      <div className={cls}>
        <div className="wc-head">
          <span className="wc-word">{normalizeWord(word) || word}</span>
          {onClose && <CloseBtn onClose={onClose} />}
        </div>
        <p className="small sub" style={{ margin: 0 }} role="alert">词典没有加载出来，请检查网络后重试。</p>
        <button type="button" className="btn btn-ghost btn-sm" onClick={() => setTries((n) => n + 1)}>
          重试
        </button>
      </div>
    );

  if (res === null)
    return (
      <div className={cls}>
        <div className="wc-head">
          <span className="wc-word">{normalizeWord(word) || word}</span>
          {onClose && <CloseBtn onClose={onClose} />}
        </div>
        <p className="small sub" style={{ margin: 0 }}>词典里没有这个词。</p>
        <div className="wc-ext">
          <a className="btn btn-ghost btn-sm" href={`https://www.youdao.com/result?word=${q}&lang=en`} target="_blank" rel="noreferrer noopener">
            有道词典
            <Icon name="external" size={14} />
          </a>
          <a className="btn btn-ghost btn-sm" href={`https://dictionary.cambridge.org/dictionary/english-chinese-simplified/${q}`} target="_blank" rel="noreferrer noopener">
            剑桥词典
            <Icon name="external" size={14} />
          </a>
        </div>
        <AddButton saved={saved} busy={busy} onClick={save} />
      </div>
    );

  const e = res.entry;
  const lemma = lemmaOf(e);
  const rank = rankLabel(e.r);
  const tags = tagLabels(e.g);
  const forms = parseForms(e.x);
  const trans = splitTranslation(e.t);
  const defs = (e.d ?? "").split("\n").map((s) => s.trim()).filter(Boolean);
  const note = res.formNote ?? (lemma ? `${e.w} 是 ${lemma.lemma} 的${lemma.label}` : null);
  const jump = lemma?.lemma ?? null;

  return (
    <div className={cls}>
      <div className="wc-head">
        <span className="wc-word">{e.w}</span>
        {canSpeak() && (
          <button type="button" className="icon-btn wc-speak" aria-label="朗读" title="朗读" onClick={() => speak(e.w)}>
            <Icon name="play" size={16} />
          </button>
        )}
        <span className="grow" />
        {onClose && <CloseBtn onClose={onClose} />}
      </div>
      {(e.p || rank || tags.length > 0) && (
        <div className="wc-meta">
          {e.p && <span className="wc-phon">/{e.p}/</span>}
          {rank && <span className="tag">{rank}</span>}
          {tags.map((t) => (
            <span key={t} className="tag tag-accent">
              {t}
            </span>
          ))}
        </div>
      )}
      {note && (
        <div className="wc-note small sub">
          {note}
          {jump && (
            <button type="button" className="wc-link" onClick={() => setWord(jump)}>
              查看 {jump}
            </button>
          )}
        </div>
      )}
      <ul className="wc-trans">
        {trans.map((t, i) => (
          <li key={i}>
            {t.pos && <span className="wc-pos">{t.pos}</span>}
            <span>{t.text}</span>
          </li>
        ))}
      </ul>
      {defs.length > 0 && (
        <div className="wc-defs">
          <button type="button" className="wc-link" aria-expanded={showDef} onClick={() => setShowDef(!showDef)}>
            {showDef ? "收起英文释义" : "英文释义"}
          </button>
          {showDef && (
            <ul className="small sub">
              {defs.map((d, i) => (
                <li key={i}>{d}</li>
              ))}
            </ul>
          )}
        </div>
      )}
      {forms.length > 0 && (
        <div className="wc-forms xsmall sub">
          {forms.map((f) => (
            <span key={f.kind}>
              {f.label}{" "}
              <button type="button" className="wc-link" onClick={() => setWord(f.word)}>
                {f.word}
              </button>
            </span>
          ))}
        </div>
      )}
      <AddButton saved={saved} busy={busy} onClick={save} />
    </div>
  );
}

function CloseBtn({ onClose }: { onClose: () => void }) {
  return (
    <button type="button" className="icon-btn" aria-label="关闭" onClick={onClose} style={{ border: 0, background: "var(--well)", width: 32, height: 32 }}>
      <Icon name="close" size={14} stroke={2} />
    </button>
  );
}

function AddButton({ saved, busy, onClick }: { saved: boolean; busy: boolean; onClick: () => void }) {
  return (
    <button type="button" className={`btn btn-sm ${saved ? "btn-soft" : "btn-primary"} wc-add`} disabled={saved || busy} onClick={onClick}>
      {saved && <Icon name="check" size={16} />}
      {saved ? "已在生词本" : "加入生词本"}
    </button>
  );
}
