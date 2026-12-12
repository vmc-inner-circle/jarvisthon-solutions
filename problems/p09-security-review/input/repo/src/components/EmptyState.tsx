export default function EmptyState(props: { title?: string }) {
  return <div className="emptystate">{props.title ?? 'EmptyState'}</div>;
}
