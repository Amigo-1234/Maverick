"use client";

import * as React from "react";
import Image from "next/image";
import Link from "next/link";
import { anyInStock, type Product } from "@/lib/catalog";
import { formatPrice } from "@/lib/site";
import { FLY_WORDS } from "./fly-words";
import { ArrowRightIcon } from "./icons";

/**
 * New-drop section for the THANK GOD I'M FLY. tee. Each colourway owns one part of the slogan, so the
 * slogan is also the colour switch. Changing colour floods the section in pixels, like the print.
 * It reads the slogan through once when it scrolls into view, then stays where the visitor leaves it.
 */
type Look = { slug: string; word: keyof typeof FLY_WORDS; text: string; colour: string; bg: string; ink: string; cta: string };
const LOOKS: Look[] = [
  { slug: "fly-tee-black", word: "thank", text: "THANK", colour: "Black", bg: "#f7f6f3", ink: "#0b0b0c", cta: "#f7f6f3" },
  { slug: "fly-tee-white", word: "god", text: "GOD I'M", colour: "White", bg: "#0b0b0c", ink: "#f7f6f3", cta: "#0b0b0c" },
  { slug: "fly-tee-red", word: "fly", text: "FLY.", colour: "Red", bg: "#f2160c", ink: "#0b0b0c", cta: "#f7f6f3" },
];
const HOLD = 1500; // how long each word stays up while the slogan reads itself out
const FLOOD = 640;

const reducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

function Word({ word, className }: { word: Look["word"]; className?: string }) {
  const w = FLY_WORDS[word];
  return <svg viewBox={`0 0 ${w.w} ${w.h}`} className={className} fill="currentColor" fillRule="evenodd" aria-hidden="true"><path d={w.d} /></svg>;
}

export function FlyDrop({ products }: { products: Product[] }) {
  const looks = LOOKS.flatMap((l) => { const product = products.find((p) => p.slug === l.slug); return product ? [{ ...l, product }] : []; });
  const [active, setActive] = React.useState(0);
  const [painted, setPainted] = React.useState(0); // the look the background currently shows
  const [back, setBack] = React.useState(false);
  const section = React.useRef<HTMLElement>(null);
  const canvas = React.useRef<HTMLCanvasElement>(null);
  const wordBox = React.useRef<HTMLDivElement>(null);
  const touched = React.useRef(false);
  const count = looks.length;

  // Read the slogan through once, the first time the section is properly in view.
  React.useEffect(() => {
    const el = section.current;
    if (!el || count < 2 || reducedMotion()) return;
    const timers: number[] = [];
    const io = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return;
      io.disconnect();
      for (let i = 1; i < count; i++) timers.push(window.setTimeout(() => { if (!touched.current) setActive(i); }, HOLD * i));
    }, { threshold: 0.5 });
    io.observe(el);
    return () => { io.disconnect(); timers.forEach(clearTimeout); };
  }, [count]);

  // Flood the next look in, square by square, from the hem upwards.
  React.useEffect(() => {
    if (active === painted) return;
    const el = section.current, c = canvas.current, box = wordBox.current, ctx = c?.getContext("2d");
    const next = LOOKS.find((l) => l.slug === looks[active]?.slug);
    let raf = 0;
    if (!el || !c || !box || !ctx || !next || reducedMotion()) { raf = requestAnimationFrame(() => setPainted(active)); return () => cancelAnimationFrame(raf); }
    const r = el.getBoundingClientRect(), b = box.getBoundingClientRect(), dpr = Math.min(2, window.devicePixelRatio || 1);
    const W = Math.round(r.width * dpr), H = Math.round(r.height * dpr);
    c.width = W; c.height = H;
    const sheet = document.createElement("canvas"); sheet.width = W; sheet.height = H;
    const s = sheet.getContext("2d")!, w = FLY_WORDS[next.word], k = Math.min(b.width / w.w, b.height / w.h);
    s.fillStyle = next.bg; s.fillRect(0, 0, W, H);
    s.scale(dpr, dpr); s.translate(b.left - r.left + (b.width - w.w * k) / 2, b.top - r.top + (b.height - w.h * k) / 2); s.scale(k, k);
    s.fillStyle = next.ink; s.fill(new Path2D(w.d), "evenodd");
    const cell = Math.ceil(Math.max(W, H) / 30), cells: [number, number, number][] = [];
    for (let y = 0; y < H; y += cell) for (let x = 0; x < W; x += cell) cells.push([x, y, 0.55 * (1 - y / H) + 0.3 * Math.random()]);
    const t0 = performance.now();
    const frame = (now: number) => {
      const t = (now - t0) / FLOOD;
      ctx.clearRect(0, 0, W, H);
      for (const [x, y, d] of cells) {
        const e = Math.min(1, (t - d) / 0.15);
        if (e <= 0) continue;
        const q = Math.ceil(cell * e), o = (cell - q) >> 1;
        ctx.drawImage(sheet, x + o, y + o, q, q, x + o, y + o, q, q);
      }
      if (t < 1) raf = requestAnimationFrame(frame); else setPainted(active);
    };
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
    // eslint-disable-next-line react-hooks/exhaustive-deps -- `looks` is derived from props that don't change after load
  }, [active, painted]);

  // Clear the flood only after the real background underneath has taken over.
  React.useLayoutEffect(() => { const c = canvas.current; c?.getContext("2d")?.clearRect(0, 0, c.width, c.height); }, [painted]);

  if (!count) return null;
  const look = looks[active], shown = looks[painted];
  const pick = (i: number) => { touched.current = true; setActive(i); setBack(false); };
  const tilt = (e: React.PointerEvent<HTMLElement>) => {
    if (e.pointerType !== "mouse") return;
    const r = e.currentTarget.getBoundingClientRect();
    e.currentTarget.style.setProperty("--tx", String((e.clientX - r.left) / r.width - 0.5));
    e.currentTarget.style.setProperty("--ty", String((e.clientY - r.top) / r.height - 0.5));
  };
  const soldOut = !anyInStock(look.product);

  return (
    <section ref={section} aria-labelledby="fly-h" onPointerMove={tilt} className="fly-drop" style={{ backgroundColor: shown.bg, color: look.ink }}>
      <h2 id="fly-h" className="sr-only">New drop: {look.product.name}</h2>
      <div className="fly-stage">
        <div ref={wordBox} className="fly-word" style={{ color: shown.ink }}><Word word={shown.word} className="h-full w-full" /></div>
      </div>
      <canvas ref={canvas} aria-hidden="true" className="pointer-events-none absolute inset-0 z-[1] h-full w-full" />

      <div className="fly-stage pointer-events-none absolute inset-x-0 top-0 z-[2]">
        {looks.map((l, i) => (
          <div key={l.slug} className="fly-shirt" data-at={i === active ? "here" : i < active ? "gone" : "next"} aria-hidden={i !== active}>
            <div className="fly-tilt">
              <div className="fly-turn" data-back={i === active && back ? "" : undefined}>
                <Image src={l.product.frontTight} alt={`${l.product.name} in ${l.colour.toLowerCase()}, front`} fill sizes="(min-width: 768px) 620px, 88vw" className="object-contain" />
                {l.product.backTight && <Image src={l.product.backTight} alt={`${l.product.name} in ${l.colour.toLowerCase()}, back`} fill sizes="(min-width: 768px) 620px, 88vw" className="fly-back object-contain" />}
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="fly-panel gutter">
        <div className="flex flex-col gap-3 md:gap-4">
          <div>
            <p className="mb-1.5 text-[15px] font-semibold" aria-hidden="true">New drop</p>
            <p className="font-display text-[2rem] uppercase leading-[0.95] md:text-5xl">{look.product.name}</p>
            <p className="price mt-1 text-lg md:text-xl" aria-live="polite">{formatPrice(look.product.price)}<span className="font-normal"> in {look.colour.toLowerCase()}{soldOut ? ", sold out" : ""}</span></p>
          </div>
          <div className="flex gap-2.5">
            <Link href={`/products/${look.slug}`} className="fly-cta" style={{ backgroundColor: look.ink, color: look.cta }}>{soldOut ? "View" : "Shop"} {look.colour.toLowerCase()} <ArrowRightIcon size={16} /></Link>
            {look.product.backTight && <button type="button" onClick={() => { touched.current = true; setBack((v) => !v); }} className="fly-cta fly-cta-line">{back ? "See front" : "See back"}</button>}
          </div>
        </div>
        <div role="group" aria-label="Choose a colour" className="fly-switch">
          {looks.map((l, i) => (
            <button key={l.slug} type="button" aria-pressed={i === active} aria-label={`${l.colour} (${l.text})`} onClick={() => pick(i)}>
              <Word word={l.word} className="h-[17px] w-auto sm:h-5 md:h-8" />
              <span>{l.colour}</span>
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}
