import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import IncidentList from '../IncidentList';

const mockIncidents = [
    {
        incident_id: 'INC-123',
        title: 'Test Incident 1',
        description: 'Description 1',
        status: 'open',
        severity: 'P1',
        ai_category: 'Database',
        created_at: '2023-01-01T00:00:00Z',
        ai_priority_score: 90
    },
    {
        incident_id: 'INC-456',
        title: 'Test Incident 2',
        description: 'Description 2',
        status: 'resolved',
        severity: 'P3',
        ai_category: 'Network',
        created_at: '2023-01-02T00:00:00Z',
        ai_priority_score: 40
    }
];

describe('IncidentList Component', () => {
    test('renders empty state when no incidents', () => {
        render(<IncidentList incidents={[]} isLoading={false} />);
        expect(screen.getByText(/No incidents found/i)).toBeInTheDocument();
    });

    test('renders list of incidents', () => {
        render(<IncidentList incidents={mockIncidents} isLoading={false} />);

        expect(screen.getByText('Test Incident 1')).toBeInTheDocument();
        expect(screen.getByText('Test Incident 2')).toBeInTheDocument();
        expect(screen.getByText('INC-123')).toBeInTheDocument();
    });

    test('renders severity badges correctly', () => {
        render(<IncidentList incidents={mockIncidents} isLoading={false} />);

        // P1 (Critical) usually has specific class/text
        const p1Badge = screen.getByText(/P1/i);
        expect(p1Badge).toHaveClass('severity-p1'); // Assuming standard severity class logic
    });
});
