"use client";

import { useId, useState, type FormEvent, type KeyboardEvent } from "react";
import type { Place } from "../lib/fare-data";

const nameKey = (name: string) => name.normalize("NFC").trim().toLowerCase();

function TownField({ label, places, value, onChange }: {
  label: string;
  places: Place[];
  value: string;
  onChange: (id: string) => void;
}) {
  const id = useId();
  const [query, setQuery] = useState<string | null>(null);
  const [open, setOpen] = useState(false);
  const [index, setIndex] = useState(-1);
  const selected = places.find((place) => place.id === value);
  const matches = places.filter((place) => [place.name_si, place.name_en].some(
    (name) => nameKey(name).includes(nameKey(query ?? "")),
  ));
  const active = open ? matches[index] : undefined;

  function choose(place: Place) {
    onChange(place.id);
    setQuery(null);
    setOpen(false);
    setIndex(-1);
  }

  function navigate(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key === "Escape") {
      setOpen(false);
      setIndex(-1);
    } else if (event.key === "Enter" && active) {
      event.preventDefault();
      choose(active);
    } else if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      setOpen(true);
      if (matches.length) {
        setIndex((previous) => event.key === "ArrowDown"
          ? (previous + 1) % matches.length
          : (previous <= 0 ? matches.length - 1 : previous - 1));
      }
    }
  }

  return (
    <div className="town-field">
      <label htmlFor={id}>{label}</label>
      <input
        id={id}
        role="combobox"
        aria-autocomplete="list"
        aria-expanded={open}
        aria-controls={`${id}-list`}
        aria-activedescendant={active ? `${id}-${active.id}` : undefined}
        autoComplete="off"
        placeholder="සිංහල හෝ English"
        value={query ?? (selected ? `${selected.name_si} · ${selected.name_en}` : "")}
        onFocus={() => setOpen(true)}
        onClick={() => setOpen(true)}
        onChange={(event) => {
          const typed = event.target.value;
          const exact = places.filter((place) => [place.name_si, place.name_en].some(
            (name) => nameKey(name) === nameKey(typed),
          ));
          onChange(exact.length === 1 ? exact[0].id : "");
          setQuery(typed);
          setOpen(true);
          setIndex(-1);
        }}
        onBlur={() => {
          setOpen(false);
          setIndex(-1);
          if (selected) setQuery(null);
        }}
        onKeyDown={navigate}
      />
      <ul id={`${id}-list`} role="listbox" aria-label={label} className="town-list" hidden={!open || !matches.length}>
        {matches.map((place) => (
          <li key={place.id} id={`${id}-${place.id}`} role="option" aria-selected={active?.id === place.id}
            onPointerDown={(event) => event.preventDefault()} onClick={() => choose(place)}>
            <span>{place.name_si}</span><span lang="en">{place.name_en}</span>
          </li>
        ))}
      </ul>
      {open && !matches.length && <p className="town-list no-town" role="status">ගැළපෙන නගරයක් හමු වුණේ නැහැ.</p>}
    </div>
  );
}

export function TownSearch({ places, from, to }: { places: Place[]; from: string; to: string }) {
  const [selection, setSelection] = useState({ from, to });
  const [error, setError] = useState("");
  const [fieldVersion, setFieldVersion] = useState(0);

  function submit(event: FormEvent<HTMLFormElement>) {
    const message = !selection.from || !selection.to
      ? "ලැයිස්තුවෙන් නගර දෙකම තෝරන්න."
      : selection.from === selection.to ? "වෙනස් නගර දෙකක් තෝරන්න." : "";
    if (message) event.preventDefault();
    setError(message);
  }

  return (
    <form className="search-form" action="/" method="get" onSubmit={submit}>
      <div className="journey-fields">
        <TownField key={`from-${fieldVersion}`} label="කොහෙන්ද?" places={places} value={selection.from}
          onChange={(id) => { setSelection((old) => ({ ...old, from: id })); setError(""); }} />
        <button className="swap-button" type="button" aria-label="නගර දෙක මාරු කරන්න"
          onClick={() => {
            setSelection((old) => ({ from: old.to, to: old.from }));
            setFieldVersion((version) => version + 1);
            setError("");
          }}>⇄</button>
        <TownField key={`to-${fieldVersion}`} label="කොහෙටද?" places={places} value={selection.to}
          onChange={(id) => { setSelection((old) => ({ ...old, to: id })); setError(""); }} />
      </div>
      <input type="hidden" name="from" value={selection.from} />
      <input type="hidden" name="to" value={selection.to} />
      <button className="primary-button" type="submit">බස් මාර්ග සොයන්න <span aria-hidden="true">→</span></button>
      {error && <p className="form-error" role="alert">{error}</p>}
    </form>
  );
}
