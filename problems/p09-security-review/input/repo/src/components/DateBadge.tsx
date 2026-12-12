export default function DateBadge(props: { title?: string }) {
  return <div className="datebadge">{props.title ?? 'DateBadge'}</div>;
}
