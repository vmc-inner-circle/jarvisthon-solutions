export default function TaskList(props: { title?: string }) {
  return <div className="tasklist">{props.title ?? 'TaskList'}</div>;
}
