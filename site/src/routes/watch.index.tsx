import { canonicalPath } from '~/lib/search-rescue.mjs'
import { createFileRoute } from '@tanstack/react-router'
import { hasPublishedVideo } from '~/lib/schema'
import { questions } from '~/lib/questions-data'
import { videoQueue } from '~/lib/video-data'
import { pageMeta } from '~/lib/seo'

export const Route = createFileRoute('/watch/')({
  head: () =>
    pageMeta(
      'Watch',
      'Published deep-sea videos and the transparent production slate for the companion faceless YouTube channel.',
      '/watch',
    ),
  component: WatchPage,
})

function WatchPage() {
  const published = questions.filter(hasPublishedVideo)
  const planned = videoQueue.filter((item) => !item.videoId)

  return (
    <main className="shell index-page">
      <header className="index-hero">
        <p className="eyebrow">Companion channel</p>
        <h1>One query. One article. One matching video.</h1>
        <p>
          Published episodes appear only after the public player, title, thumbnail, date, duration, transcript,
          and chapters are complete. The production slate below remains explicit about unfinished work.
        </p>
      </header>

      <section className="watch-section" aria-labelledby="published-videos">
        <div className="section-heading">
          <div>
            <p className="eyebrow">Published</p>
            <h2 id="published-videos">Which episodes can you watch now?</h2>
          </div>
          <span>{published.length} live</span>
        </div>
        {published.length ? (
          <div className="watch-grid">
            {published.map((record) => (
              <article className="watch-card" id={record.slug} key={record.slug}>
                <div className="video-frame">
                  <iframe
                    src={`https://www.youtube-nocookie.com/embed/${record.video.videoId}`}
                    title={record.video.title || record.question}
                    loading="lazy"
                    allowFullScreen
                  />
                </div>
                <div>
                  <p className="eyebrow">Published {record.video.uploadDate}</p>
                  <h3>{record.video.title}</h3>
                  <p>{record.directAnswer}</p>
                  <a href={`/questions/${record.slug}/`}>Read the canonical sourced article →</a>
                </div>
              </article>
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <strong>No verified matching videos are available in this library right now.</strong>
            <p>Visit the <a href="https://www.youtube.com/@howweknowdeep">How We Know channel</a> for current videos, or read the canonical articles below. An article gets a player only when the exact public recording is verified.</p>
          </div>
        )}
      </section>

      <section className="watch-section" aria-labelledby="production-slate">
        <div className="section-heading">
          <div>
            <p className="eyebrow">Production queue</p>
            <h2 id="production-slate">What is in the initial twenty-video release sequence?</h2>
          </div>
          <span>{planned.length} without a verified public player</span>
        </div>
        <div className="queue-table">
          {videoQueue.map((item) => (
            <div className="queue-row" key={item.sequence}>
              <span>{String(item.sequence).padStart(2, '0')}</span>
              <div>
                <strong>{item.query}</strong>
                <small>
                  {item.articlePath ? <a href={canonicalPath(item.articlePath)}>Canonical article</a> : 'Article admission required'}
                </small>
              </div>
              <em>{questions.find((record) => record.slug === item.articleSlug)?.video.status === 'unavailable' ? 'unavailable' : item.videoId ? 'published' : item.status}</em>
            </div>
          ))}
        </div>
      </section>
    </main>
  )
}
