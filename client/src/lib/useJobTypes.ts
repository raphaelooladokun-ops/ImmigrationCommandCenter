import { useEffect, useState } from 'react';
import { api } from '../api/client';

export interface JobTypeConfig {
  label: string;
  track: 'cerpac' | 'quota';
  subjectType: 'company' | 'quota_position' | 'expatriate';
  checklist: string[];
  quotaGate: boolean;
  itfGate: boolean;
  nsitfGate: boolean;
  portalTarget: string;
}

let cache: Record<string, JobTypeConfig> | null = null;

export function useJobTypes() {
  const [types, setTypes] = useState<Record<string, JobTypeConfig> | null>(cache);
  useEffect(() => {
    if (cache) return;
    api.get<Record<string, JobTypeConfig>>('/meta/job-types').then((d) => {
      cache = d;
      setTypes(d);
    });
  }, []);
  return types;
}
