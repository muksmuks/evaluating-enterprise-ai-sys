---
id: DOC-0021
title: "Design: Rendering scheduled reports in Beacon Insights"
date: 2025-07-28
type: "design_doc"
product: "Beacon Insights"
author: "Amelia Alvarez"
status: "draft"
---
# Design: Rendering scheduled reports in Beacon Insights

**Author:** Amelia Alvarez
**Reviewer:** Meera Hughes
**Date:** 2025-07-28
**Status:** Draft

This document is not yet approved. Several questions in the final section are still open, and the recommendation may change once they are answered.

## Context

Beacon Insights lets customers build dashboards, scheduled reports and metric alerts on top of their company data. A scheduled report runs at a set time, collects the results of one or more queries, and sends the output to recipients by email or stores it for download.

Today, scheduled reports are delivered as a link to a rendered web page, or as a set of CSV attachments. Customers have asked for a single, fixed-layout file they can circulate to people who do not have access to Beacon Insights, such as board members or external auditors. They have also asked that the file look the same as the dashboard they designed, including chart order, titles, colour and page breaks.

The current CSV output cannot meet that request, because it carries data but no layout. The web link can show the layout, but it requires a login and the page can change after the report was sent.

This design covers how scheduled reports are rendered into a shareable file. It does not cover changes to the dashboard editor or to how queries are scheduled.

## Goals

- Produce a fixed-layout file for each scheduled report run, with a stable record of what was shown.
- Keep the output as close as possible to the on-screen dashboard.
- Keep rendering reliable when many reports run at the same time, including at the start of the month.
- Avoid adding a separate rendering product for customers to learn.

## Option A: Browser-based rendering

In this option, a headless browser loads the dashboard page for each scheduled run, waits for the charts to finish drawing, and prints the page to PDF.

**Advantages**

- It reuses the existing front-end code, so there is less new code to maintain.
- Any chart type the dashboard supports is rendered without extra work.

**Disadvantages**

- Browser rendering depends on timing. Charts may be captured before data has loaded, or while an animation is still running.
- Fonts, colour profiles and print margins differ between browser versions, so the same report may look slightly different after an upgrade.
- Running a browser for each report is expensive in memory and CPU, and it makes capacity planning harder.
- Authentication has to be passed into the headless session, which adds a security surface we would prefer to avoid.

## Option B: Server-side rendering to PDF

In this option, a rendering service on the back end reads the saved dashboard definition, runs the queries, and lays out the output using a fixed template engine. The service produces the PDF directly, without loading a page in a browser.

**Advantages**

- The output is deterministic. The same definition and the same data produce the same file.
- No browser is needed, so the service is smaller and easier to scale.
- Authentication stays on the server, and the rendering service only sees data the report owner is allowed to access.

**Disadvantages**

- Each chart type needs a server-side drawing routine. The current dashboard supports a wider range of chart types than the first version of the renderer would cover.
- Some dashboard styling would have to be duplicated in the template, which creates a risk of drift between the two.

## Recommendation

We recommend server-side rendering to PDF rather than browser-based rendering. Exports then match the on-screen layout, because both are generated from the same saved dashboard definition. The main work is keeping the chart drawing routines and the dashboard styling in step, and we propose a shared style file to manage that.

For the first release, we would limit the renderer to the chart types used most often in scheduled reports. Other chart types would fall back to a table of values, with a note in the file saying so. This keeps the initial scope manageable and gives us real usage data before we decide on the rest.

## Open questions

1. **Chart coverage.** Which chart types must be supported in the first release? We need a list from the customer success team before we commit to a scope.
2. **Style sharing.** Can the dashboard styling be moved into a shared file that both the web front end and the renderer read? Meera Hughes has raised a concern that the front-end build may not support this without changes.
3. **Retention.** How long should rendered files be kept, and who may download them after the report run ends?
4. **Large reports.** What is the maximum number of pages we will render in one run? We have not yet measured how long a long report takes to lay out.
5. **Fonts.** Which fonts will the renderer embed, and do they cover the characters our customers use in titles and labels?

Until these questions are answered, this design remains a Draft and needs review before implementation begins. Feedback should be added as comments on this document.
