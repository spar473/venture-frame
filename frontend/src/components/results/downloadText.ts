import type { Dispatch, SetStateAction } from "react";

/** What the user typed for the next downloads. The editor holds it, so a change of tab keeps it;
 * it is never saved in the project. */
export interface DownloadText { reportDate: string; notes: string; memoDate: string }
export const NO_DOWNLOAD_TEXT: DownloadText = { reportDate: "", notes: "", memoDate: "" };
export type DownloadTextState = [DownloadText, Dispatch<SetStateAction<DownloadText>>];

/** A browser reports a half-typed date as empty; without this check the file would lack it. */
export const UNFINISHED_DATE = "Finish or clear the date first.";
export const LAST_DATE = "9999-12-31";
