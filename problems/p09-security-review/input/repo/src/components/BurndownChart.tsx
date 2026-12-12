export default function BurndownChart(props: { title?: string }) {
  return <div className="burndownchart">{props.title ?? 'BurndownChart'}</div>;
}
