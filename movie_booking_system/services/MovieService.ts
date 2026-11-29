import { Movie } from "../domain/Movie";
import { Show } from "../domain/Show";

export class MovieService {
  private movies = new Map<string, Movie>();
  private shows = new Map<string, Show>();

  addMovie(m: Movie): void { this.movies.set(m.id, m); }
  addShow(s: Show): void { this.shows.set(s.id, s); }
  getShow(id: string): Show | undefined { return this.shows.get(id); }

  searchByName(query: string): Movie[] {
    const q = query.toLowerCase();
    return [...this.movies.values()].filter((m) => m.name.toLowerCase().includes(q));
  }

  showsForMovie(movieId: string, city?: string, theaterCity?: (theaterId: string) => string): Show[] {
    return [...this.shows.values()]
      .filter((s) => s.movieId === movieId)
      .filter((s) => !city || !theaterCity || theaterCity(s.theaterId) === city)
      .sort((a, b) => a.startTime.getTime() - b.startTime.getTime());
  }
}
