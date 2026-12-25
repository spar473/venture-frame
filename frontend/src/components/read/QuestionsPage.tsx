import type { Project, ScreeningSummary } from "../../api/types";
import { companyName, questionText } from "./readText";
import type { ReadLinks } from "./ShortlistPage";

/** The few questions to put to each company, for the whole shortlist on one page. */
export function QuestionsPage({ project, summary, links }: { project: Project; summary: ScreeningSummary; links: ReadLinks }) {
  const readings = new Map((summary.readings?.alternatives ?? []).map(r => [r.alternative_id, r]));
  const noOrder = summary.bounds?.status === "available";
  const order = noOrder ? summary.bounds?.listing_order ?? [] : summary.rows.map(r => r.alternative_id);
  return <>
    <h1 tabIndex={-1}>What to ask each company first</h1>
    <p className="read-lead">{noOrder ? "The unknown ratings come first. Companies are not ranked." : "The answers that could change this partner's order come first. That order is a preference, not a chance of success."}
      {noOrder && " Fit with a partner is a preference, not a chance of success."}</p>
    <ul className="read-asks">{order.map(id => {
      const asked = readings.get(id)?.ask_first ?? [];
      return <li key={id}><h2><a href={links.company(id)}>{companyName(project, id)}</a></h2>
        {asked.length ? <ol className="read-questions">{asked.map(item => <li key={item.criterion_id}>{questionText(project, item)}</li>)}</ol> : <p>Nothing stands out.</p>}</li>;
    })}</ul>
    <p className="read-links"><a href={links.questions}>See every open question</a></p>
  </>;
}
