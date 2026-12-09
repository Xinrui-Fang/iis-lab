import { Link } from 'react-router-dom'
import { assetUrl } from '../lib/assets'
import { displayTitles, researchProjects } from '../data/research'
import styles from './ResearchGrid.module.css'

export function ResearchGrid() {
  return (
    <ul className={styles.grid}>
      {researchProjects.map((project) => {
        const { primary, secondary } = displayTitles(project)
        return (
          <li key={project.slug} className={styles.item}>
            <Link to={`/research/${project.slug}`} className={styles.card}>
              <div className={styles.media}>
                <img
                  src={assetUrl(project.thumb)}
                  alt={primary}
                  className={styles.image}
                  loading="lazy"
                  width={500}
                  height={400}
                />
              </div>
              <div className={styles.caption}>
                <h2 className={styles.title}>{primary}</h2>
                {secondary ? <p className={styles.subtitle}>{secondary}</p> : null}
              </div>
            </Link>
          </li>
        )
      })}
    </ul>
  )
}
