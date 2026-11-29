export enum CrewRole {
  ACTOR = "ACTOR",
  DIRECTOR = "DIRECTOR",
  PRODUCER = "PRODUCER",
}

// One class instead of Actor/Director/Producer: they only differ by role.
export class Crew {
  constructor(
    public readonly id: string,
    public readonly name: string,
    public readonly role: CrewRole,
  ) {}
}

export class Movie {
  constructor(
    public readonly id: string,
    public readonly name: string,
    public readonly genre: string,
    public readonly language: string,
    public readonly durationMinutes: number,
    public readonly crew: Crew[] = [],
  ) {}

  crewByRole(role: CrewRole): Crew[] {
    return this.crew.filter((c) => c.role === role);
  }
}
