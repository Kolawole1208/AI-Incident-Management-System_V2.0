import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import IncidentForm from '../IncidentForm';

// Mock the AI endpoint check
const mockTestAiEndpoint = jest.fn();
// Mock submit handler
const mockSubmit = jest.fn();

describe('IncidentForm Component', () => {
    beforeEach(() => {
        jest.clearAllMocks();
    });

    test('renders form fields correctly', () => {
        render(
            <IncidentForm
                onSubmit={mockSubmit}
                isLoading={false}
                aiEndpointStatus="Not tested"
                onTestAiEndpoint={mockTestAiEndpoint}
            />
        );

        expect(screen.getByLabelText(/Title/i)).toBeInTheDocument();
        expect(screen.getByLabelText(/Description/i)).toBeInTheDocument();
        expect(screen.getByLabelText(/Service Impacted/i)).toBeInTheDocument();
        expect(screen.getByLabelText(/Affected Users/i)).toBeInTheDocument();
        expect(screen.getByText(/Submit Incident with AI Analysis/i)).toBeInTheDocument();
    });

    test('updates input fields on change', () => {
        render(
            <IncidentForm
                onSubmit={mockSubmit}
                isLoading={false}
                aiEndpointStatus="Not tested"
                onTestAiEndpoint={mockTestAiEndpoint}
            />
        );

        const titleInput = screen.getByLabelText(/Title/i);
        fireEvent.change(titleInput, { target: { value: 'Test Incident' } });
        expect(titleInput.value).toBe('Test Incident');
    });

    test('calls onSubmit with form data when submitted', async () => {
        render(
            <IncidentForm
                onSubmit={mockSubmit}
                isLoading={false}
                aiEndpointStatus="Not tested"
                onTestAiEndpoint={mockTestAiEndpoint}
            />
        );

        // Fill out the form
        fireEvent.change(screen.getByLabelText(/Title/i), { target: { value: 'Database Error' } });
        fireEvent.change(screen.getByLabelText(/Description/i), { target: { value: 'Connection failed' } });
        fireEvent.change(screen.getByLabelText(/Service Impacted/i), { target: { value: 'DB' } });
        fireEvent.change(screen.getByLabelText(/Affected Users/i), { target: { value: '100' } });

        // Submit
        fireEvent.click(screen.getByText(/Submit Incident with AI Analysis/i));

        // Check if onSubmit was called
        expect(mockSubmit).toHaveBeenCalledTimes(1);
        expect(mockSubmit).toHaveBeenCalledWith(
            expect.objectContaining({
                title: 'Database Error',
                description: 'Connection failed',
                service_impacted: 'DB',
                affected_users: '100'
            }),
            expect.any(Function) // The callback function
        );
    });

    test('shows loading state when submitting', () => {
        render(
            <IncidentForm
                onSubmit={mockSubmit}
                isLoading={true}
                aiEndpointStatus="Not tested"
                onTestAiEndpoint={mockTestAiEndpoint}
            />
        );

        expect(screen.getByText(/🤖 AI Processing.../i)).toBeInTheDocument();
        expect(screen.getByRole('button', { name: /AI Processing/i })).toBeDisabled();
    });
});
