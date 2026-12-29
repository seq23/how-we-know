import type { QuestionPageRecord } from '~/lib/types'
import { hasPublishedVideo } from '~/lib/schema'

export function VideoPanel({ record }: { record: QuestionPageRecord }) {
  if (!hasPublishedVideo(record)) {
    return (
      <aside className="video-pending">
        <p className="eyebrow">Companion video</p>
        <h2>Is there a video for this question?</h2>
        <p>
          {record.video.status === 'unavailable'
            ? 'The previously linked companion video is unavailable. Read the sourced answer below; a player and transcript will appear here only when a public recording can be verified.'
            : 'Not yet. Read the sourced answer below; the companion episode will appear here when it is published.'}
        </p>

      </aside>
    )
  }

  return (
    <section className="video-panel">
      <div className="video-frame">
        <iframe
          src={`https://www.youtube-nocookie.com/embed/${record.video.videoId}`}
          title={record.video.title || record.question}
          loading="lazy"
          allowFullScreen
        />
      </div>
      <h2>{record.video.title}</h2>
      <a href={`/watch/#${record.slug}`}>Open in the Watch library</a>
      {record.video.chapters.length > 0 && (
        <details className="video-details">
          <summary>Video chapters</summary>
          <ol>
            {record.video.chapters.map((chapter) => (
              <li key={`${chapter.time}-${chapter.title}`}>
                <span>{chapter.time}</span> {chapter.title}
              </li>
            ))}
          </ol>
        </details>
      )}
      {record.video.transcript && (
        <details className="video-details">
          <summary>Transcript</summary>
          <p>{record.video.transcript}</p>
        </details>
      )}
    </section>
  )
}
