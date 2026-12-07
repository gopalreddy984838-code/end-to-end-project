import React from 'react';
export default function ResultSection({title, children}) { if (!children) return null; return <section className="result-card"><h3>{title}</h3><div className="result-content">{children}</div></section>; }
